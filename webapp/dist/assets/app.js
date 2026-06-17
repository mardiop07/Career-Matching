const apiBase = "http://127.0.0.1:8000";

// --- Header / Health UI ---
const apiStatus = document.getElementById("apiStatus");
const statusEl = document.getElementById("status");
const btnHealth = document.getElementById("btnHealth");

const apiBaseEl = document.getElementById("apiBase");
if (apiBaseEl) apiBaseEl.textContent = apiBase;

// --- Matching PDF + URL UI ---
const cvFile = document.getElementById("cvFile");   // <input type="file" id="cvFile" accept="application/pdf">
const jobUrl = document.getElementById("jobUrl");   // <input id="jobUrl">
const btnMatch = document.getElementById("btnMatch"); // bouton "Lancer le matching"

// --- "Pages" (sections) ---
const matchSection = document.getElementById("matching");
const resultSection = document.getElementById("result");
const resultMeta = document.getElementById("resultMeta");
const resultContent = document.getElementById("resultContent");
const btnBack = document.getElementById("btnBack");

// ---------------- Helpers ----------------
function setStatus(msg, isErr = false) {
  if (!statusEl) return;
  statusEl.textContent = msg || "";
  statusEl.style.color = isErr ? "#ffb4b4" : "";
}

function isValidUrl(url) {
  try {
    const u = new URL(url);
    return u.protocol === "http:" || u.protocol === "https:";
  } catch {
    return false;
  }
}

function showError(message) {
  setStatus(message, true);
  alert(message); 
}

function showResultPage() {
  if (matchSection) matchSection.style.display = "none";
  if (resultSection) resultSection.style.display = "block";
  window.location.hash = "#result";
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function showMatchingPage() {
  if (resultSection) resultSection.style.display = "none";
  if (matchSection) matchSection.style.display = "block";
  window.location.hash = "#matching";
  window.scrollTo({ top: 0, behavior: "smooth" });
}

// ---------------- API calls ----------------
async function health() {
  try {
    const r = await fetch(`${apiBase}/health`);
    if (!r.ok) throw new Error("HTTP " + r.status);

    if (apiStatus) apiStatus.textContent = "✅ OK";
    setStatus("API disponible.");
  } catch (e) {
    if (apiStatus) apiStatus.textContent = "❌ KO";
    setStatus("API indisponible.", true);
  }
}

async function runPdfUrlMatching() {
  // 1) Validate PDF
  const file = cvFile?.files?.[0];
  if (!file) return showError("Veuillez importer votre CV (PDF uniquement).");

  const isPdf =
    file.type === "application/pdf" ||
    file.name.toLowerCase().endsWith(".pdf");

  if (!isPdf) return showError("Format invalide : veuillez importer un fichier PDF uniquement.");

  // 2) Validate URL
  const url = (jobUrl?.value || "").trim();
  if (!url) return showError("Veuillez coller l’URL de l’offre.");
  if (!isValidUrl(url)) return showError("URL invalide : veuillez entrer une URL http(s) correcte.");

  // 3) UI loading
  btnMatch.disabled = true;
  const oldLabel = btnMatch.textContent;
  btnMatch.textContent = "Analyse en cours...";
  setStatus("Analyse en cours…");

  if (resultContent) resultContent.textContent = "Chargement…";

  try {
    // 4) Send FormData to API
    const form = new FormData();
    form.append("cv_pdf", file);
    form.append("job_url", url);

    // endpoint 
    const res = await fetch(`${apiBase}/api/match`, {
      method: "POST",
      body: form,
    });

    if (!res.ok) {
      const errTxt = await res.text();
      throw new Error(errTxt || `Erreur API (${res.status})`);
    }

    const data = await res.json();

    // 5) Navigate to result "page"
    showResultPage();

    // 6) Render
    if (resultMeta) resultMeta.textContent = `Offre analysée : ${url}`;

    // On accepte soit score=0.82, soit score_percent=82, etc.
    const scorePct =
      typeof data.score_percent === "number"
        ? Math.round(data.score_percent)
        : Math.round((data.score ?? 0) * 100);

    const cosine = data.cosine ?? data.cosine_similarity ?? "—";
    const version = data.model_version ?? data.version ?? "—";

    if (resultContent) {
      resultContent.innerHTML = `
        <div style="font-size:34px;font-weight:900;margin:6px 0;">
          ${scorePct}%
        </div>
        <div class="muted" style="line-height:1.7;">
          Similarité cosine : <b>${cosine}</b><br/>
          Modèle : <b>${version}</b>
        </div>
      `;
    }

    setStatus("Terminé ✅");
  } catch (e) {
    console.error(e);
    showError("Impossible de lancer le matching. Vérifie l’API et réessaie.");
  } finally {
    btnMatch.disabled = false;
    btnMatch.textContent = oldLabel || "Lancer le matching";
  }
}

// ---------------- Events ----------------
if (btnHealth) btnHealth.onclick = health;
if (btnMatch) btnMatch.onclick = runPdfUrlMatching;
if (btnBack) btnBack.onclick = (e) => {
  e.preventDefault();
  showMatchingPage();
};

// ---------------- Init ----------------
health();

if (window.location.hash === "#result") {
  showResultPage();
} else {
  showMatchingPage();
}
