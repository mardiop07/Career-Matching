from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from pypdf import PdfReader
import io
import requests
from bs4 import BeautifulSoup

import json
import sys
import numpy as np
import joblib

from scripts.features import CVJobEmbedder
from pydantic import BaseModel
from scripts.feedback_manager import init_feedback_db, save_feedback
from scripts.retrain import run_retraining

from serving import jobs_provider
import asyncio 

import re
from html import unescape

import os

from dotenv import load_dotenv
load_dotenv()



N8N_AGENT_WEBHOOK_URL = os.getenv(
    "N8N_AGENT_WEBHOOK_URL",
    "http://n8n:5678/webhook/0bb763e2-0247-4b9c-a048-c77bdf355641"
)

app = FastAPI()

# =====================
# Paths
# =====================
BASE_DIR = Path(__file__).resolve().parent
if not (BASE_DIR / "artifacts").exists():
    BASE_DIR = BASE_DIR.parent
WEB_DIR = BASE_DIR / "webapp" / "dist"
ASSETS_DIR = WEB_DIR / "assets"

# =====================
# ML - Load artifacts
# =====================
ARTIFACTS_DIR = BASE_DIR / "artifacts"
MODEL_PATH = ARTIFACTS_DIR / "baseline_logreg.joblib"
META_PATH = ARTIFACTS_DIR / "baseline_logreg_metadata.json"

MODEL = joblib.load(MODEL_PATH) if MODEL_PATH.exists() else None
METADATA = json.loads(META_PATH.read_text(encoding="utf-8")) if META_PATH.exists() else {}
MODEL_VERSION = METADATA.get("model_version", "baseline-logreg")
THRESHOLD = float(METADATA.get("decision_threshold", 0.5))


sys.path.append(str(BASE_DIR))
EMBEDDER = CVJobEmbedder()

# =====================
# API
# =====================
@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.get("/health")
def health_alias():
    return {"status": "ok"}

def get_job_link(job: dict) -> str | None:
    """
    Retourne un lien cliquable vers l'offre :
    1) Lien externe (LinkedIn, site entreprise) si dispo
    2) Sinon lien Google Jobs (share_link)
    """
    # Priorité : lien direct vers l'offre
    apply_options = job.get("apply_options")
    if apply_options and isinstance(apply_options, list):
        for opt in apply_options:
            link = opt.get("link")
            if link:
                return link

    # Fallback : lien Google Jobs
    share_link = job.get("share_link")
    if share_link:
        return share_link

    return None



@app.post("/api/jobs-search")
def jobs_search(
    job_title: str = Form(...),
    location: str = Form("France"),
):
    try:
        jobs = jobs_provider.fetch_top_jobs(job_title)

        if isinstance(jobs, dict) and "error" in jobs:
            raise HTTPException(status_code=500, detail=jobs["error"])

        results = []
        for job in jobs[:10]:
            results.append({
                "title": clean_html_to_text(job.get("title")),
                "company": clean_html_to_text(job.get("company_name")),
                "location": clean_html_to_text(job.get("location")),
                "description": clean_html_to_text(job.get("description") or job.get("snippet") or ""),
                "link": get_job_link(job),
                "source": clean_html_to_text(job.get("via", "serpapi")),
            })


        return {
            "job_title": job_title,
            "location": location,
            "count": len(results),
            "results": results
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def clean_html_to_text(value: str | None) -> str:
    if not value or not isinstance(value, str):
        return ""
    value = unescape(value)

    soup = BeautifulSoup(value, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    text = soup.get_text(" ", strip=True)
    text = re.sub(r"\s+", " ", text).strip()

    # filtre les sorties 
    if text.lower() in {"</div>", "<div>", "div"}:
        return ""
    if re.fullmatch(r"(</?\w+>\s*)+", text, flags=re.IGNORECASE):
        return ""
    if re.sub(r"</?\w+>", "", text, flags=re.IGNORECASE).strip() == "":
        return ""
    return text

async def extract_text_from_pdf(upload: UploadFile) -> str:
    """
    Read PDF bytes safely in async FastAPI and extract text with pypdf.
    """
    data = await upload.read()
    if not data:
        return ""

    reader = PdfReader(io.BytesIO(data))
    pages_text = []
    for page in reader.pages:
        t = page.extract_text() or ""
        pages_text.append(t)

    return "\n".join(pages_text).strip()


def extract_text_from_url(url: str) -> str:
    """
    Naive web page text extraction (may be blocked on some sites like LinkedIn).
    """
    headers = {"User-Agent": "Mozilla/5.0"}
    r = requests.get(url, headers=headers, timeout=15)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")
    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    # Priorité à main/article si présents
    root = soup.find("main") or soup.find("article") or soup.body or soup
    text = root.get_text(separator="\n", strip=True)

    lines = [ln.strip() for ln in text.splitlines() if len(ln.strip()) > 30]
    return "\n".join(lines).strip()


@app.post("/api/match")
async def match(
    cv_pdf: UploadFile = File(...),
    job_url: str = Form(...),
    debug: bool = Form(False),  
    email: str = Form(None),
    consent: bool = Form(False),
    trigger_agent: bool = Form(True),
):
    print("EMAIL REÇU :", email)
    print("CONSENT REÇU :", consent)
    try:
        cv_text = await extract_text_from_pdf(cv_pdf)
        job_text = extract_text_from_url(job_url)

        debug_info = {}
        if debug:
            debug_info = {
                "debug_cv_chars": len(cv_text),
                "debug_job_chars": len(job_text),
                "debug_cv_preview": cv_text[:200],
                "debug_job_preview": job_text[:200],
            }

        if not cv_text or not job_text:
            return {
                "score_percent": 0,
                "cosine": 0.0,
                "model_version": "empty-input",
                **debug_info,
            }

        feats = EMBEDDER.embed_pair(cv_text, job_text)
        feats = np.asarray(feats, dtype=float)

        if feats.ndim != 1:
            raise ValueError(f"bad-features-dim: feats.ndim={feats.ndim}")

        if debug:
            debug_info["debug_feats_len"] = int(feats.shape[0])

        # attend 768 embeddings + 1 cosine
        if feats.shape[0] != 769:
            raise ValueError(f"bad-features-len: got {feats.shape[0]}, expected 769")

        # Similarité cosine = première feature
        cosine_val = float(feats[0])

        # Fallback sans modèle
        if MODEL is None:
            score = max(0.0, min(100.0, (cosine_val + 1.0) / 2.0 * 100.0))
            return {
                "score_percent": float(round(score, 2)),
                "cosine": float(round(cosine_val, 4)),
                "model_version": "cosine-fallback",
                **debug_info,
            }

        # Modèle chargé
        logit = float(MODEL.decision_function(feats.reshape(1, -1))[0])
        proba = 1.0 / (1.0 + np.exp(-logit))
        score_percent = proba * 100.0
        print(f"SCORE_PERCENT : {score_percent}")

        agent_payload = {
            "email": email,
            "score_percent": float(round(score_percent, 2)),
            "job_url": job_url,
            "model_version": MODEL_VERSION,
        }

        # =====================
        # Trigger n8n Agent IA
        # =====================
        agent_triggered = False

        if trigger_agent and consent and email and score_percent >= 20:
            job_title = ""
            if job_text:
                job_title = job_text.splitlines()[0].strip()[:120]
            if not job_title:
                job_title = job_url[:120]

            payload = {
                "email": email,
                "score": float(round(score_percent, 2)),
                "cv_id": cv_pdf.filename or "cv",
                "job_id": job_url,
                "job_title": job_title,
                "job_description": job_text[:4000],
                "job_url": job_url,
                "model_version": MODEL_VERSION,
                # optionnel mais tr?s utile pour l'agent
                "cv_text": cv_text[:6000],
                "job_text": job_text[:6000],
            }
            print("PAYLOAD ENVOYÉ À N8N :", payload)
            try:
                print(f"[N8N] POST {N8N_AGENT_WEBHOOK_URL}")
                print(f"[N8N] payload keys: {list(payload.keys())}")
                r = requests.post(
                    N8N_AGENT_WEBHOOK_URL,
                    json=payload,
                    timeout=10
                )
                print(f"[N8N] status={r.status_code} body={r.text[:200]}")
                r.raise_for_status()
                agent_triggered = True
            except Exception as e:
                # on ne bloque JAMAIS l'API si n8n est down
                print("[WARN] n8n agent trigger failed:", e)
        else:
            print(f"[N8N] not triggered consent={consent} email_present={bool(email)} score={score_percent}")


        return {
            "score_percent": float(round(score_percent, 2)),
            "cosine": float(round(cosine_val, 4)),
            "model_version": MODEL_VERSION,
            "is_match": bool(proba >= THRESHOLD),
            "threshold": THRESHOLD,
            "agent_triggered": agent_triggered,
            **debug_info,
        }

    except requests.exceptions.RequestException as e:
        # Erreurs réseau/scraping
        raise HTTPException(status_code=400, detail=f"Erreur lors du scraping de l'URL: {e}")
    except Exception as e:
        # Toutes les autres erreurs (PDF, embeddings, modèle, etc.)
        raise HTTPException(status_code=500, detail=str(e))


# =====================
# Trigger agent (manual)
# =====================
@app.post("/api/agent-trigger")
def agent_trigger(
    job_url: str = Form(...),
    score: float = Form(...),
    email: str = Form(None),
    consent: bool = Form(False),
):
    if not (consent and email and score >= 20):
        return {"status": "skipped"}

    try:
        job_text = extract_text_from_url(job_url)
        job_title = ""
        if job_text:
            job_title = job_text.splitlines()[0].strip()[:120]
        if not job_title:
            job_title = job_url[:120]

        payload = {
            "email": email,
            "score": float(round(score, 2)),
            "cv_id": "cv",
            "job_id": job_url,
            "job_title": job_title,
            "job_description": job_text[:4000],
            "job_url": job_url,
            "model_version": MODEL_VERSION,
            "cv_text": "",
            "job_text": job_text[:6000],
        }

        r = requests.post(N8N_AGENT_WEBHOOK_URL, json=payload, timeout=10)
        r.raise_for_status()
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# =====================
# Plusieurs offres
# =====================
@app.post("/api/match-search")
async def match_search(
    cv_pdf: UploadFile = File(...),
    job_title: str = Form(...),
    location: str = Form("France"),
):
    try:
        # =====================
        # Lecture du CV
        # =====================
        cv_text = await extract_text_from_pdf(cv_pdf)
        if not cv_text:
            raise HTTPException(status_code=400, detail="CV illisible")

        # =====================
        # Récupération des offres
        # =====================
        raw_jobs = jobs_provider.fetch_top_jobs(job_title)
        if not raw_jobs:
            return {"results": [], "message": "Aucune offre trouvée"}

        model_used = MODEL_VERSION if MODEL is not None else "cosine-fallback"
        results = []

        # =====================
        # Scoring des offres
        # =====================
        for idx, job in enumerate(raw_jobs[:10], start=1):
            job_url = get_job_link(job)
            if not job_url:
                continue

            try:
                job_text = extract_text_from_url(job_url)
            except Exception:
                continue

            if len(job_text) < 200:
                continue

            feats = EMBEDDER.embed_pair(cv_text, job_text)
            feats = np.asarray(feats, dtype=float)

            if feats.shape[0] != 769:
                continue

            # Similarité cosine = première feature 
            cosine_val = float(feats[0])

            if MODEL is None:
                proba = (cosine_val + 1.0) / 2.0
            else:
                logit = float(MODEL.decision_function(feats.reshape(1, -1))[0])
                proba = 1.0 / (1.0 + np.exp(-logit))

            score_percent = round(proba * 100.0, 2)

            results.append({
                "job_id": f"job_{idx}",
                "title": job.get("title"),
                "company": job.get("company_name"),
                "location": job.get("location"),
                "description": clean_html_to_text(job.get("description") or job.get("snippet") or ""),
                "link": job_url,
                "score_percent": score_percent,
                "is_match": bool(proba >= THRESHOLD),
            })

        # =====================
        # Tri par score
        # =====================
        results = sorted(results, key=lambda x: x["score_percent"], reverse=True)

        return {
            "job_title": job_title,
            "count": len(results),
            "model_version": model_used,
            "threshold": THRESHOLD,
            "results": results,
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# =====================
# FRONT 
# =====================
# Ne bloque PAS l'API si le front dist/assets n'existe pas
if WEB_DIR.exists() and ASSETS_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")

    @app.get("/")
    def index():
        return FileResponse(str(WEB_DIR / "index.html"))

    @app.get("/{path:path}")
    def spa_fallback(path: str):
        if path.startswith(("api", "docs", "openapi")):
            raise HTTPException(status_code=404, detail="Not found")
        return FileResponse(str(WEB_DIR / "index.html"))
else:
    print(f"[WARN] WEB_DIR/ASSETS_DIR introuvables: {WEB_DIR} — front statique désactivé")


# =====================
# Feedback Manager
# =====================
@app.on_event("startup")
def startup_event():
    init_feedback_db()


class FeedbackRequest(BaseModel):
    cv_id: str
    job_id: str
    score: float
    outcome: int


@app.post("/feedback")
def send_feedback(feedback: FeedbackRequest):
    try:
        count = save_feedback(feedback.dict())
        if count % 1 == 0: #changer la valeur pour ajuster la fréquence de ré-entraînement
            print("Lancement du ré-entraînement du modèle avec les nouveaux feedbacks...")
            run_retraining()
            return {"status": "success", "message": "Feedback reçu & Modèle mis à jour !"}
        return {"status": "success", "message": "Feedback enregistré"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))





