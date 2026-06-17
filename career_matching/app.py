import streamlit as st
import requests
import streamlit.components.v1 as components
import os
import re
import html

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")


# Configuration
st.set_page_config(page_title="Career Matching", page_icon="📄", layout="wide")

def call_jobs_search(api_base: str, job_title: str) -> dict:
    data = {"job_title": job_title, "location": "France"}
    r = requests.post(f"{api_base}/api/jobs-search", data=data, timeout=30)
    if not r.ok:
        raise RuntimeError(r.text)
    return r.json()

def call_match_search(api_base: str, pdf_bytes: bytes, filename: str, job_title: str) -> dict:
    files = {"cv_pdf": (filename, pdf_bytes, "application/pdf")}
    data = {"job_title": job_title, "location": "France"}
    r = requests.post(f"{api_base}/api/match-search", files=files, data=data, timeout=180)
    if not r.ok:
        raise RuntimeError(r.text or f"Erreur API ({r.status_code})")
    return r.json()

def call_match(
    api_base: str,
    pdf_bytes: bytes,
    filename: str,
    job_url: str,
    email: str | None = None,
    consent: bool = False,
    trigger_agent: bool = True,
) -> dict:
    files = {"cv_pdf": (filename, pdf_bytes, "application/pdf")}
    data = {"job_url": job_url, "debug": "false"}
    if consent:
        data["consent"] = "true"
        if email:
            data["email"] = email
    data["trigger_agent"] = "true" if trigger_agent else "false"
    r = requests.post(f"{api_base}/api/match", files=files, data=data, timeout=120)
    if not r.ok:
        raise RuntimeError(r.text or f"Erreur API ({r.status_code})")
    return r.json()

def call_agent_trigger(api_base: str, job_url: str, score: float, email: str, consent: bool) -> dict:
    data = {"job_url": job_url, "score": score}
    if consent:
        data["consent"] = "true"
        data["email"] = email
    r = requests.post(f"{api_base}/api/agent-trigger", data=data, timeout=30)
    if not r.ok:
        raise RuntimeError(r.text or f"Erreur API ({r.status_code})")
    return r.json()

# -------------------- CSS PROFESSIONNEL --------------------
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap');

/* Variables */
:root {
  --primary: #6366f1;
  --primary-dark: #4f46e5;
  --accent: #ec4899;
  --success: #10b981;
  --warning: #f59e0b;
  --bg-main: #fafbfc;
  --bg-card: #ffffff;
  --text-primary: #0f172a;
  --text-secondary: #64748b;
  --border: #e2e8f0;
  --shadow: rgba(99, 102, 241, 0.08);
}

html, body, [data-testid="stAppViewContainer"] {
  background: var(--bg-main) !important;
  color: var(--text-primary) !important;
  font-family: 'Inter', sans-serif !important;
}

.block-container {
  padding-top: 1rem !important;
  padding-bottom: 3rem;
  max-width: 1280px;
}

/* Hero */
.hero {
  padding: 60px 0 50px 0;
  position: relative;
}

.hero h1 {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 56px;
  font-weight: 700;
  line-height: 1.1;
  margin: 0 0 20px 0;
  background: linear-gradient(135deg, var(--text-primary) 0%, var(--primary) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero p {
  font-size: 19px;
  line-height: 1.6;
  color: var(--text-secondary);
  margin: 0 0 32px 0;
  max-width: 680px;
}

.hero-stats {
  display: flex;
  gap: 40px;
  margin-top: 40px;
}

.hero-stat-value {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 32px;
  font-weight: 700;
  color: var(--primary);
}

.hero-stat-label {
  font-size: 14px;
  color: var(--text-secondary);
  font-weight: 500;
  margin-top: 4px;
}

.hero-tags {
  display: flex;
  gap: 12px;
  margin-top: 28px;
  flex-wrap: wrap;
}

.tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
  background: white;
  border: 1px solid var(--border);
  padding: 8px 16px;
  border-radius: 10px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.02);
}

/* Sections */
.section {
  padding: 40px 0;
}

.section h2 {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 40px;
  font-weight: 700;
  margin: 0 0 12px 0;
}

.section-subtitle {
  font-size: 18px;
  color: var(--text-secondary);
  line-height: 1.6;
  max-width: 700px;
  margin-bottom: 40px;
}

/* Cards */
.card {
  background: white;
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 32px;
  transition: all 0.3s ease;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.02);
}

.card:hover {
  border-color: var(--primary);
  box-shadow: 0 12px 32px var(--shadow);
  transform: translateY(-4px);
}

/* Masque tout bloc de code parasite dans les cards */
.card pre,
.card code {
  display: none !important;
}

.card-title {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 18px;
  font-weight: 600;
  margin: 0 0 8px 0;
}

.card-helper {
  color: var(--text-secondary);
  font-size: 14px;
  margin-top: 8px;
  line-height: 1.5;
}

/* KPI */
.kpi {
  background: white;
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 24px;
  position: relative;
  overflow: hidden;
}

.kpi::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 4px;
  background: linear-gradient(90deg, var(--primary) 0%, var(--accent) 100%);
}

.kpi-label {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 12px;
}

.kpi-value {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 48px;
  font-weight: 700;
  line-height: 1;
  background: linear-gradient(135deg, var(--primary) 0%, var(--accent) 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.kpi-trend {
  display: inline-flex;
  align-items: center;
  margin-top: 12px;
  font-size: 14px;
  font-weight: 600;
  color: var(--success);
}

.progress {
  height: 12px;
  background: var(--bg-main);
  border: 1px solid var(--border);
  border-radius: 8px;
  overflow: hidden;
  margin-top: 16px;
}

.progress-bar {
  height: 100%;
  background: linear-gradient(90deg, var(--primary) 0%, var(--accent) 100%);
  transition: width 1s ease;
  box-shadow: 0 0 20px rgba(99, 102, 241, 0.3);
}

/* Team */
.team-card {
  background: white;
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 32px 24px;
  text-align: center;
  height: 100%;
  transition: all 0.3s ease;
}

.team-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 32px var(--shadow);
  border-color: var(--primary);
}

.team-avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--primary) 0%, var(--accent) 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 20px;
  font-size: 28px;
  font-weight: 700;
  color: white;
  box-shadow: 0 8px 24px var(--shadow);
  font-family: 'Space Grotesk', sans-serif;
}

.team-name {
  font-family: 'Space Grotesk', sans-serif;
  font-size: 18px;
  font-weight: 600;
  margin-bottom: 16px;
}

.team-links {
  display: flex;
  gap: 12px;
  justify-content: center;
  margin-top: auto;
  flex-wrap: wrap;
}

.team-link {
  display: inline-flex;
  padding: 8px 16px;
  background: var(--bg-main);
  border: 1px solid var(--border);
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
  text-decoration: none;
  transition: all 0.2s ease;
}

.team-link:hover {
  background: var(--primary);
  color: white;
  border-color: var(--primary);
}

/* Buttons */
.stButton > button {
  border-radius: 12px !important;
  padding: 14px 32px !important;
  font-weight: 600 !important;
  font-size: 15px !important;
  transition: all 0.3s ease !important;
  font-family: 'Inter', sans-serif !important;
}

.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%) !important;
  color: white !important;
  border: none !important;
  box-shadow: 0 4px 16px var(--shadow) !important;
}

.stButton > button[kind="primary"]:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 8px 24px var(--shadow) !important;
}

.stButton > button[kind="secondary"] {
  background: white !important;
  border: 1px solid var(--border) !important;
  color: var(--text-primary) !important;
}

.stButton > button[kind="secondary"]:hover {
  border-color: var(--primary) !important;
  background: var(--bg-main) !important;
}

/* Inputs */
[data-testid="stTextInput"] input {
  border-radius: 12px !important;
  border: 1px solid var(--border) !important;
  padding: 12px 16px !important;
  font-size: 15px !important;
  transition: all 0.2s ease !important;
}

[data-testid="stTextInput"] input:focus {
  border-color: var(--primary) !important;
  box-shadow: 0 0 0 3px var(--shadow) !important;
}

[data-testid="stFileUploader"] {
  background: white !important;
  border: 2px dashed var(--border) !important;
  border-radius: 16px !important;
  padding: 32px !important;
  transition: all 0.3s ease !important;
}

[data-testid="stFileUploader"]:hover {
  border-color: var(--primary) !important;
  background: rgba(99, 102, 241, 0.02) !important;
}

/* Footer */
.footer {
  margin-top: 80px;
  padding: 40px 0;
  border-top: 1px solid var(--border);
  text-align: center;
  color: var(--text-secondary);
  font-size: 14px;
}

.footer-links {
  display: flex;
  gap: 24px;
  justify-content: center;
  margin-top: 20px;
}

.footer-link {
  color: var(--text-secondary);
  text-decoration: none;
  font-size: 14px;
  transition: color 0.2s ease;
}

.footer-link:hover {
  color: var(--primary);
}

/* ==================== RESPONSIVE DESIGN ==================== */

/* Tablettes (max-width: 1024px) */
@media (max-width: 1024px) {
  .hero h1 {
    font-size: 48px;
  }
  
  .hero p {
    font-size: 17px;
  }
  
  .section h2 {
    font-size: 36px;
  }
  
  .hero-stats {
    gap: 32px;
  }
  
  .hero-stat-value {
    font-size: 28px;
  }
}

/* Tablettes portrait et grands mobiles (max-width: 768px) */
@media (max-width: 768px) {
  .block-container {
    padding-top: 0.5rem !important;
    padding-left: 1rem !important;
    padding-right: 1rem !important;
  }
  
  .hero {
    padding: 40px 0 30px 0;
  }
  
  .hero h1 {
    font-size: 36px;
  }
  
  .hero p {
    font-size: 16px;
  }
  
  .section h2 {
    font-size: 32px;
  }
  
  .section-subtitle {
    font-size: 16px;
  }
  
  .hero-stats {
    flex-wrap: wrap;
    gap: 24px;
    justify-content: center;
  }
  
  .hero-stat-value {
    font-size: 24px;
  }
  
  .hero-stat-label {
    font-size: 13px;
  }
  
  .hero-tags {
    justify-content: center;
  }
  
  .tag {
    font-size: 12px;
    padding: 6px 12px;
  }
  
  .card {
    padding: 24px;
  }
  
  .card-title {
    font-size: 16px;
  }
  
  .card-helper {
    font-size: 13px;
  }
  
  .kpi {
    padding: 20px;
  }
  
  .kpi-value {
    font-size: 36px;
  }
  
  .kpi-label {
    font-size: 12px;
  }
  
  .team-avatar {
    width: 70px;
    height: 70px;
    font-size: 24px;
  }
  
  .team-name {
    font-size: 16px;
  }
  
  .team-links {
    flex-direction: column;
    gap: 8px;
  }
  
  .team-link {
    width: 100%;
    justify-content: center;
  }
  
  .footer {
    margin-top: 60px;
    padding: 32px 0;
  }
}

/* Mobiles (max-width: 480px) */
@media (max-width: 480px) {
  .hero h1 {
    font-size: 28px;
  }
  
  .hero p {
    font-size: 15px;
    margin-bottom: 24px;
  }
  
  .section h2 {
    font-size: 28px;
  }
  
  .section-subtitle {
    font-size: 15px;
  }
  
  .hero-stats {
    flex-direction: column;
    gap: 20px;
    align-items: center;
    text-align: center;
  }
  
  .hero-stat-value {
    font-size: 32px;
  }
  
  .hero-tags {
    gap: 8px;
  }
  
  .tag {
    font-size: 11px;
    padding: 6px 10px;
  }
  
  .card {
    padding: 20px;
  }
  
  .kpi {
    padding: 16px;
  }
  
  .kpi-value {
    font-size: 32px;
  }
  
  .kpi-trend {
    font-size: 13px;
  }
  
  .progress {
    height: 10px;
  }
  
  .team-card {
    padding: 24px 16px;
  }
  
  .team-avatar {
    width: 60px;
    height: 60px;
    font-size: 20px;
  }
  
  .stButton > button {
    padding: 12px 24px !important;
    font-size: 14px !important;
  }
  
  [data-testid="stTextInput"] input {
    padding: 10px 14px !important;
    font-size: 14px !important;
  }
  
  [data-testid="stFileUploader"] {
    padding: 24px 16px !important;
  }
  
  .footer {
    margin-top: 48px;
    padding: 24px 0;
    font-size: 13px;
  }
  
  .footer-links {
    flex-direction: column;
    gap: 12px;
  }
}

/* Petits mobiles (max-width: 360px) */
@media (max-width: 360px) {
  .hero h1 {
    font-size: 24px;
  }
  
  .section h2 {
    font-size: 24px;
  }
  
  .hero-stat-value {
    font-size: 28px;
  }
  
  .kpi-value {
    font-size: 28px;
  }
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
components.html(
    """
    <script>
      const scrubDivTokens = () => {
        document.querySelectorAll('.card').forEach(card => {
          card.querySelectorAll('*').forEach(el => {
            el.childNodes.forEach(node => {
              if (node.nodeType === Node.TEXT_NODE && node.textContent.trim() === '</div>') {
                node.textContent = '';
              }
            });
          });
        });
      };
      const setupObserver = () => {
        const root = document.body || document.documentElement;
        if (!root) return;
        scrubDivTokens();
        const observer = new MutationObserver(scrubDivTokens);
        observer.observe(root, { childList: true, subtree: true, characterData: true });
      };
      if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', setupObserver, { once: true });
      } else {
        setupObserver();
      }
    </script>
    """,
    height=0,
)

# -------------------- Helpers --------------------
def is_valid_url(url: str) -> bool:
    return bool(url) and (url.startswith("http://") or url.startswith("https://"))

def normalize_url(url: str) -> str:
    u = (url or "").strip()
    if not u:
        return ""
    if not u.startswith(("http://", "https://")):
        u = "https://" + u
    return u

def strip_html(text: str) -> str:
    # Unescape then remove HTML tags and collapse whitespace for safe previews
    cleaned = html.unescape(text or "")
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()

def is_only_tag(text: str) -> bool:
    return bool(re.fullmatch(r"</?\w+\s*>", (text or "").strip()))

def is_meaningful(text: str) -> bool:
    return bool(re.search(r"[A-Za-zÀ-ÿ0-9]", text or ""))

# -------------------- Session State --------------------
if "last_result" not in st.session_state:
    st.session_state.last_result = None
if "last_url" not in st.session_state:
    st.session_state.last_url = ""
if "current_page" not in st.session_state:
    st.session_state.current_page = "accueil"

if "jobs_results" not in st.session_state:
    st.session_state.jobs_results = None
if "match_results" not in st.session_state:
    st.session_state.match_results = None

# Multi-URL state
if "multi_results" not in st.session_state:
    st.session_state.multi_results = []
if "num_urls" not in st.session_state:
    st.session_state.num_urls = 2
if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0
if "form_version" not in st.session_state:
    st.session_state.form_version = 0
if "reset_requested" not in st.session_state:
    st.session_state.reset_requested = False

def do_reset_multi():
    st.session_state["multi_results"] = []
    st.session_state["num_urls"] = 2
    st.session_state["form_version"] = st.session_state.get("form_version", 0) + 1
    for k in list(st.session_state.keys()):
        if k.startswith("url_input_"):
            del st.session_state[k]
    st.session_state["uploader_key"] = st.session_state.get("uploader_key", 0) + 1

def request_reset_multi():
    st.session_state["reset_requested"] = True

if st.session_state.get("reset_requested", False):
    st.session_state["reset_requested"] = False
    do_reset_multi()
    st.rerun()


# -------------------- HEADER & MENU --------------------
col_logo, col_spacer = st.columns([3, 1])
with col_logo:
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 16px; margin-bottom: 24px;">
          <div style="width: 48px; height: 48px; border-radius: 12px; background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%); 
                      display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 12px rgba(99, 102, 241, 0.25);">
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M12 2L2 7L12 12L22 7L12 2Z" fill="white" opacity="0.9"/>
              <path d="M2 17L12 22L22 17" stroke="white" stroke-width="2" stroke-linecap="round"/>
              <path d="M2 12L12 17L22 12" stroke="white" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </div>
          <div>
            <h1 style="font-family: 'Space Grotesk', sans-serif; font-size: 28px; font-weight: 700; margin: 0; color: #0f172a;">
              Career Matching
            </h1>
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )

# Menu de navigation
st.markdown("<div style='margin-bottom: 32px;'>", unsafe_allow_html=True)
menu_col1, menu_col2, menu_col3, menu_col4, menu_spacer = st.columns([1.2, 1.2, 1.2, 1, 4])

with menu_col1:
    if st.button(
        "Accueil",
        key="nav_accueil",
        use_container_width=True,
        type="primary" if st.session_state.current_page == "accueil" else "secondary"
    ):
        st.session_state.current_page = "accueil"
        st.rerun()

with menu_col2:
    if st.button(
        "Matching",
        key="nav_matching",
        use_container_width=True,
        type="primary" if st.session_state.current_page == "matching" else "secondary"
    ):
        st.session_state.current_page = "matching"
        st.rerun()

with menu_col3:
    if st.button(
        "Agent IA",
        key="nav_agent",
        use_container_width=True,
        type="primary" if st.session_state.current_page == "agent" else "secondary"
    ):
        st.session_state.current_page = "agent"
        st.rerun()

with menu_col4:
    if st.button(
        "Équipe",
        key="nav_about",
        use_container_width=True,
        type="primary" if st.session_state.current_page == "about" else "secondary"
    ):
        st.session_state.current_page = "about"
        st.rerun()

st.markdown("</div>", unsafe_allow_html=True)
st.markdown("<hr style='border: none; border-top: 1px solid #e2e8f0; margin: 0 0 32px 0;'>", unsafe_allow_html=True)

# ==================== PAGES ====================

# --- PAGE ACCUEIL ---
# --- PAGE ACCUEIL AMÉLIORÉE ---
# Cette section remplace la page d'accueil existante dans streamlit_app.py
# Lignes à remplacer : environ ligne 750-850

if st.session_state.current_page == "accueil":
    st.markdown('<div class="hero">', unsafe_allow_html=True)
    st.markdown(
        """
        <h1>Trouvez votre match parfait</h1>
        <p>
          Analysez instantanément la compatibilité entre votre CV et n\'importe quelle offre d\'emploi 
          grâce à l\'intelligence artificielle. Obtenez un score de matching précis, des explications 
          détaillées et des conseils personnalisés pour maximiser vos chances.
        </p>
        """,
        unsafe_allow_html=True
    )
    
    # Bouton CTA vers le matching
    col_cta1, col_cta2, col_cta3 = st.columns([1, 2, 1])
    with col_cta2:
        if st.button(" Commencer l'analyse", type="primary", use_container_width=True, key="cta_matching"):
            st.session_state.current_page = "matching"
            st.rerun()
    
    st.markdown(
        """
        <div class="hero-stats">
          <div>
            <div class="hero-stat-value">95%</div>
            <div class="hero-stat-label">Précision moyenne</div>
          </div>
          <div>
            <div class="hero-stat-value">&lt;30s</div>
            <div class="hero-stat-label">Temps d\'analyse</div>
          </div>
          <div>
            <div class="hero-stat-value">100+</div>
            <div class="hero-stat-label">CV analysés</div>
          </div>
        </div>
        
        <div class="hero-tags">
          <span class="tag"> Score intelligent</span>
          <span class="tag"> Conseils personnalisés</span>
          <span class="tag"> Résultats instantanés</span>
          <span class="tag"> Confidentiel</span>
        </div>
        """,
        unsafe_allow_html=True
    )
    st.markdown("</div>", unsafe_allow_html=True)
    
    # ==================== SECTION FONCTIONNALITÉS ====================
    st.write("")
    st.write("")
    st.markdown("<h2 style='text-align: center; font-family: Space Grotesk, sans-serif; margin-bottom: 16px;'>🎯 Nos Fonctionnalités</h2>", unsafe_allow_html=True)
    st.markdown(
        """
        <p style='text-align: center; color: var(--text-secondary); font-size: 18px; margin-bottom: 48px; max-width: 800px; margin-left: auto; margin-right: auto;'>
          Trois modes d'analyse puissants pour vous accompagner dans votre recherche d'emploi
        </p>
        """,
        unsafe_allow_html=True
    )
    
    feat1, feat2, feat3 = st.columns(3, gap="large")
    
    with feat1:
        st.markdown(
            """
            <div class="card" style="text-align: center; height: 100%; display: flex; flex-direction: column;">
              <div style="background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%); 
                          width: 80px; height: 80px; border-radius: 20px; display: flex; 
                          align-items: center; justify-content: center; margin: 0 auto 20px; 
                          box-shadow: 0 8px 24px rgba(99, 102, 241, 0.25);">
                <span style="font-size: 40px;">🔎</span>
              </div>
              <h3 style="font-family: 'Space Grotesk', sans-serif; font-size: 22px; margin-bottom: 16px; color: #6366f1;">
                Recherche par Domaine
              </h3>
              <p style="color: var(--text-secondary); font-size: 15px; line-height: 1.7; margin-bottom: 20px; flex-grow: 1;">
                Trouvez automatiquement les meilleures offres d'emploi correspondant à votre profil dans un domaine spécifique.
              </p>
              <div style="background: rgba(99, 102, 241, 0.08); padding: 16px; border-radius: 12px; margin-top: auto;">
                <div style="font-size: 13px; color: var(--text-secondary); line-height: 1.6; text-align: left;">
                  <strong style="color: #6366f1; display: block; margin-bottom: 8px;">✓ Idéal pour :</strong>
                  • Explorer un marché<br>
                  • Découvrir des opportunités<br>
                  • Obtenir des scores comparatifs
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with feat2:
        st.markdown(
            """
            <div class="card" style="text-align: center; height: 100%; display: flex; flex-direction: column;">
              <div style="background: linear-gradient(135deg, #ec4899 0%, #f43f5e 100%); 
                          width: 80px; height: 80px; border-radius: 20px; display: flex; 
                          align-items: center; justify-content: center; margin: 0 auto 20px; 
                          box-shadow: 0 8px 24px rgba(236, 72, 153, 0.25);">
                <span style="font-size: 40px;">🔗</span>
              </div>
              <h3 style="font-family: 'Space Grotesk', sans-serif; font-size: 22px; margin-bottom: 16px; color: #ec4899;">
                Analyse Multi-URLs
              </h3>
              <p style="color: var(--text-secondary); font-size: 15px; line-height: 1.7; margin-bottom: 20px; flex-grow: 1;">
                Comparez jusqu'à 10 offres d'emploi simultanément et identifiez celles qui correspondent le mieux à votre profil.
              </p>
              <div style="background: rgba(236, 72, 153, 0.08); padding: 16px; border-radius: 12px; margin-top: auto;">
                <div style="font-size: 13px; color: var(--text-secondary); line-height: 1.6; text-align: left;">
                  <strong style="color: #ec4899; display: block; margin-bottom: 8px;">✓ Idéal pour :</strong>
                  • Comparer plusieurs offres<br>
                  • Prioriser vos candidatures<br>
                  • Vue d'ensemble comparative
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with feat3:
        st.markdown(
            """
            <div class="card" style="text-align: center; height: 100%; display: flex; flex-direction: column;">
              <div style="background: linear-gradient(135deg, #10b981 0%, #059669 100%); 
                          width: 80px; height: 80px; border-radius: 20px; display: flex; 
                          align-items: center; justify-content: center; margin: 0 auto 20px; 
                          box-shadow: 0 8px 24px rgba(16, 185, 129, 0.25);">
                <span style="font-size: 40px;">🎯</span>
              </div>
              <h3 style="font-family: 'Space Grotesk', sans-serif; font-size: 22px; margin-bottom: 16px; color: #10b981;">
                Analyse Single URL
              </h3>
              <p style="color: var(--text-secondary); font-size: 15px; line-height: 1.7; margin-bottom: 20px; flex-grow: 1;">
                Analyse approfondie d'une offre spécifique avec des recommandations personnalisées et un suivi automatisé optionnel.
              </p>
              <div style="background: rgba(16, 185, 129, 0.08); padding: 16px; border-radius: 12px; margin-top: auto;">
                <div style="font-size: 13px; color: var(--text-secondary); line-height: 1.6; text-align: left;">
                  <strong style="color: #10b981; display: block; margin-bottom: 8px;">✓ Idéal pour :</strong>
                  • Analyse détaillée<br>
                  • Lettre de motivation IA<br>
                  • Suivi de candidature
                </div>
              </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    # ==================== SECTION COMMENT ÇA MARCHE ====================
    st.write("")
    st.write("")
    st.markdown("<h2 style='text-align: center; font-family: Space Grotesk, sans-serif; margin-bottom: 48px;'>💡 Comment ça marche ?</h2>", unsafe_allow_html=True)
    
    step1, step2, step3 = st.columns(3, gap="large")
    
    with step1:
        st.markdown(
            """
            <div class="card" style="text-align: center;">
              <div style="font-size: 48px; margin-bottom: 16px;">📄</div>
              <h3 style="font-family: 'Space Grotesk', sans-serif; font-size: 20px; margin-bottom: 12px;">1. Importez votre CV</h3>
              <p style="color: var(--text-secondary); font-size: 15px; line-height: 1.6;">
                Téléchargez votre CV au format PDF. Notre système extrait automatiquement vos compétences, 
                expériences et qualifications.
              </p>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with step2:
        st.markdown(
            """
            <div class="card" style="text-align: center;">
              <div style="font-size: 48px; margin-bottom: 16px;">🔗</div>
              <h3 style="font-family: 'Space Grotesk', sans-serif; font-size: 20px; margin-bottom: 12px;">2. Choisissez votre mode</h3>
              <p style="color: var(--text-secondary); font-size: 15px; line-height: 1.6;">
                Sélectionnez le mode d'analyse adapté à vos besoins : recherche par domaine, 
                comparaison multi-URLs ou analyse détaillée.
              </p>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with step3:
        st.markdown(
            """
            <div class="card" style="text-align: center;">
              <div style="font-size: 48px; margin-bottom: 16px;">✨</div>
              <h3 style="font-family: 'Space Grotesk', sans-serif; font-size: 20px; margin-bottom: 12px;">3. Obtenez vos résultats</h3>
              <p style="color: var(--text-secondary); font-size: 15px; line-height: 1.6;">
                En moins de 30 secondes, recevez un score de compatibilité détaillé avec des recommandations 
                personnalisées pour améliorer votre candidature.
              </p>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    
    # ==================== SECTION AVANTAGES AGENT IA ====================
    st.write("")
    st.write("")
    st.markdown(
        """
        <div style="background: linear-gradient(135deg, rgba(99, 102, 241, 0.05) 0%, rgba(236, 72, 153, 0.05) 100%); 
                    border-radius: 20px; padding: 48px 32px; text-align: center; border: 2px solid var(--primary); margin-top: 48px;">
          <h2 style="font-family: 'Space Grotesk', sans-serif; font-size: 32px; margin-bottom: 16px; color: var(--text-primary);">
             Agent IA Intelligent
          </h2>
          <p style="color: var(--text-secondary); font-size: 18px; margin-bottom: 32px; max-width: 800px; margin-left: auto; margin-right: auto;">
            Notre système d'apprentissage continu s'améliore grâce à vos retours et génère automatiquement 
            des lettres de motivation personnalisées pour maximiser vos chances de succès.
          </p>
          <div style="display: flex; justify-content: center; gap: 32px; flex-wrap: wrap;">
            <div style="flex: 1; min-width: 250px; max-width: 300px;">
              <div style="font-size: 36px; margin-bottom: 12px;">📧</div>
              <strong style="display: block; font-size: 16px; margin-bottom: 8px;">Suivi Automatisé</strong>
              <p style="font-size: 14px; color: var(--text-secondary);">
                Emails de suivi personnalisés après vos candidatures
              </p>
            </div>
            <div style="flex: 1; min-width: 250px; max-width: 300px;">
              <div style="font-size: 36px; margin-bottom: 12px;">✍️</div>
              <strong style="display: block; font-size: 16px; margin-bottom: 8px;">Lettres IA</strong>
              <p style="font-size: 14px; color: var(--text-secondary);">
                Génération de lettres de motivation ultra-personnalisées
              </p>
            </div>
            <div style="flex: 1; min-width: 250px; max-width: 300px;">
              <div style="font-size: 36px; margin-bottom: 12px;">🔄</div>
              <strong style="display: block; font-size: 16px; margin-bottom: 8px;">Amélioration Continue</strong>
              <p style="font-size: 14px; color: var(--text-secondary);">
                Le modèle s'améliore avec chaque retour utilisateur
              </p>
            </div>
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )

# --- PAGE MATCHING  ---
elif st.session_state.current_page == "matching":
    st.markdown('<div class="section">', unsafe_allow_html=True)
    st.markdown("<h2>Analyse de compatibilité</h2>", unsafe_allow_html=True)
    st.markdown(
        """
        <p class="section-subtitle">
          Importez votre CV et recherchez des offres d'emploi, ou analysez directement des URLs spécifiques.
        </p>
        """,
        unsafe_allow_html=True
    )

    # =========================
    # SECTION CV 
    # =========================
    st.markdown(
        """
        <div class="card" style="margin-bottom: 24px;">
          <div class="card-title">Votre CV</div>
          <div class="card-helper">Importez votre CV une seule fois pour tous les types d'analyses</div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    uploaded_cv = st.file_uploader(
        "CV (PDF)",
        type=["pdf"],
        label_visibility="collapsed",
        key="cv_uploader_main",
        help="Ce CV sera utilisé pour toutes vos analyses"
    )

    if uploaded_cv:
        st.success(f"✅ CV chargé : {uploaded_cv.name}")

    st.markdown("---")

    # =========================
    # TABS POUR LES DIFFÉRENTS MODES
    # =========================
    tab1, tab2, tab3 = st.tabs(["🔎 Recherche par domaine", "🔗 Analyse Multi-URLs", "🎯 Analyse Single URL"])

    # =========================
    # TAB 1 : RECHERCHE PAR DOMAINE
    # =========================
    with tab1:
        st.markdown(
            """
            <div class="card" style="margin-bottom: 24px;">
              <div class="card-title"> Rechercher des offres par domaine</div>
              <div class="card-helper">
                Indiquez le métier ou domaine souhaité (ex : Data Scientist, DevOps, Marketing…)
              </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        job_domain = st.text_input(
            "Domaine / Métier",
            placeholder="Ex: Data Scientist, Software Engineer...",
            key="job_domain_input"
        )

        col_search1, col_search2 = st.columns([2, 1])
        
        with col_search1:
            search_jobs = st.button(
                "🔍 Rechercher des offres",
                type="primary",
                use_container_width=True,
                key="search_jobs_btn"
            )
        
        with col_search2:
            if uploaded_cv:
                auto_match = st.checkbox("Auto-match avec CV", value=True, key="auto_match_check")
            else:
                auto_match = False
                st.info("Uploadez un CV pour activer l'auto-match")


        if search_jobs:
            if not job_domain.strip():
                st.error("⚠️ Veuillez entrer un domaine ou un métier.")
            else:
                with st.spinner("🔍 Recherche des offres en cours..."):
                    try:
                        res = call_jobs_search(API_BASE, job_domain.strip())
                        st.session_state.jobs_results = res
                        
                        # Auto-match si CV uploadé et option activée
                        if auto_match and uploaded_cv:
                            with st.spinner("📊 Calcul des scores de compatibilité..."):
                                match_res = call_match_search(
                                    API_BASE,
                                    uploaded_cv.getvalue(),
                                    uploaded_cv.name,
                                    job_domain.strip()
                                )
                                st.session_state.match_results = match_res
                        else:
                            st.session_state.match_results = None
                            
                    except Exception as e:
                        st.error("❌ Erreur lors de la recherche des offres")
                        st.exception(e)

        # =========================
        # AFFICHAGE DES RÉSULTATS DE RECHERCHE
        # =========================
        if st.session_state.jobs_results is not None:
            res = st.session_state.jobs_results

            if "results" not in res:
                st.warning("⚠️ Réponse inattendue de l'API")
                st.write(res)
            else:
                st.markdown(f"### 📄 {res['count']} offres trouvées")

                # Bouton pour lancer le matching si pas encore fait
                if not st.session_state.match_results and uploaded_cv:
                    if st.button("🎯 Calculer les scores de compatibilité", type="primary", use_container_width=True, key="manual_match_btn"):
                        with st.spinner("📊 Scoring des offres en cours..."):
                            try:
                                match_res = call_match_search(
                                    API_BASE,
                                    uploaded_cv.getvalue(),
                                    uploaded_cv.name,
                                    job_domain.strip()
                                )
                                st.session_state.match_results = match_res
                                st.rerun()
                            except Exception as e:
                                st.error("❌ Erreur lors du scoring des offres.")
                                st.exception(e)

                # Affichage des offres
                scored_results = st.session_state.match_results.get("results") if st.session_state.match_results else None
                jobs_to_render = scored_results if scored_results else res["results"]

                # Tri par score si disponible
                if scored_results:
                    jobs_to_render = sorted(jobs_to_render, key=lambda x: x.get("score_percent", 0), reverse=True)

                for idx, job in enumerate(jobs_to_render, 1):
                    card_border = "var(--border)"
                    badge_bg = "#eef2ff"
                    badge_color = "#4338ca"
                    score_badge_html = ""
                    score_label_html = ""
                    score_label_container = ""

                    def clean_field(value: str | None, fallback: str) -> str:
                        cleaned = strip_html(value or "")
                        cleaned = re.sub(r"</?div[^>]*>", " ", cleaned, flags=re.IGNORECASE)
                        cleaned = cleaned.replace("<", "").replace(">", "")
                        cleaned = re.sub(r"\s+", " ", cleaned).strip()
                        if is_only_tag(cleaned) or not is_meaningful(cleaned):
                            return fallback
                        return html.escape(cleaned)

                    title = clean_field(job.get("title", ""), "Offre")
                    company = clean_field(job.get("company", ""), "—")
                    location = clean_field(job.get("location", ""), "—")

                    if isinstance(job, dict) and "score_percent" in job:
                        score_pct = round(float(job["score_percent"]))
                        is_match = bool(job.get("is_match"))
                        
                        if score_pct >= 80:
                            card_border = "#10b981"
                            badge_bg = "rgba(16, 185, 129, 0.12)"
                            badge_color = "#10b981"
                            badge_text = "🔥 EXCELLENT"
                        elif score_pct >= 60:
                            card_border = "#f59e0b"
                            badge_bg = "rgba(245, 158, 11, 0.12)"
                            badge_color = "#f59e0b"
                            badge_text = "✨ BON"
                        else:
                            badge_text = "💡 À considérer"

                        score_badge_html = f"""
                          <div style="position:absolute; left:-12px; top:18px; background:{badge_bg}; color:{badge_color};
                                      border:1px solid {badge_color}; border-radius:999px; padding:6px 10px;
                                      font-weight:700; font-size:12px; box-shadow:0 6px 18px rgba(15,23,42,0.08);">
                            {score_pct}%
                          </div>
                        """
                        score_label_html = f"""
                          <span style="background:{badge_bg}; color:{badge_color}; padding:4px 12px; border-radius:999px; font-size:12px; font-weight:600;">
                            {badge_text}
                          </span>
                        """
                        score_label_container = f"""
                          <div style="margin-top: 10px; display: flex; align-items: center; gap: 10px; flex-wrap: wrap;">
                            {score_label_html}
                          </div>
                        """

                    st.markdown(
                        f"""
                        <div class="card" style="margin-bottom: 16px; border: 2px solid {card_border}; position: relative; padding-left: 40px;">
                          {score_badge_html}
                          <div style="display: flex; justify-content: space-between; align-items: start; gap: 16px;">
                            <div style="flex: 1;">
                              <div style="color: var(--text-secondary); font-size: 12px; margin-bottom: 4px;">#{idx}</div>
                              <strong style="font-size: 16px;">{title}</strong><br>
                              <span style="color: var(--text-secondary);">
                                {company} • {location}
                              </span>
                              {score_label_container}
                            </div>
                          </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )


                  

                    if job.get("link"):
                        st.link_button("Voir l'offre", job["link"], use_container_width=True)
                    else:
                        st.caption("Lien indisponible")
                    
                    st.markdown("<br>", unsafe_allow_html=True)

    # =========================
    # TAB 2 : MULTI-URLs
    # =========================
    with tab2:
        st.markdown(
            """
            <div class="card">
              <div class="card-title"> Analyse de plusieurs offres</div>
              <div class="card-helper">Ajoutez jusqu'à 10 URLs d'offres d'emploi pour une analyse comparative</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        email_multi = st.text_input(
            "Votre adresse email (optionnel)",
            placeholder="exemple@email.com",
            key="email_multi_input",
        )
        consent_multi = st.checkbox(
            "J'accepte d'?tre contact? par email pour le suivi de mes candidatures et l'am?lioration du mod?le IA",
            value=False,
            key="consent_multi_check",
        )

        col_add, col_remove, col_info = st.columns([1.2, 1.2, 2.6])
        with col_add:
            if st.button("➕ Ajouter une URL", key="add_url_btn", use_container_width=True):
                if st.session_state.num_urls < 10:
                    st.session_state.num_urls += 1
                    st.rerun()

        with col_remove:
            if st.button("➖ Retirer une URL", key="remove_url_btn", use_container_width=True):
                if st.session_state.num_urls > 1:
                    st.session_state.num_urls -= 1
                    st.rerun()

        with col_info:
            st.markdown(
                f"""
                <div style="padding: 8px 16px; background: rgba(99, 102, 241, 0.1); border-radius: 8px; text-align: center; margin-top: 3px;">
                    <span style="color: var(--primary); font-weight: 600;">{st.session_state.num_urls} URL(s) configurée(s)</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        job_urls_list = []
        v = st.session_state.form_version

        # Affichage des champs URL
        if st.session_state.num_urls <= 2:
            for i in range(st.session_state.num_urls):
                url_input = st.text_input(
                    f" Offre {i+1}",
                    placeholder="https://www.linkedin.com/jobs/view/...",
                    key=f"url_input_{v}_{i}",
                )
                if url_input.strip():
                    job_urls_list.append(url_input.strip())
        else:
            for i in range(0, st.session_state.num_urls, 2):
                col1, col2 = st.columns(2, gap="medium")
                with col1:
                    url_input = st.text_input(
                        f" Offre {i+1}",
                        placeholder="https://www.linkedin.com/jobs/view/...",
                        key=f"url_input_{v}_{i}",
                    )
                    if url_input.strip():
                        job_urls_list.append(url_input.strip())
                with col2:
                    if i + 1 < st.session_state.num_urls:
                        url_input = st.text_input(
                            f" Offre {i+2}",
                            placeholder="https://www.linkedin.com/jobs/view/...",
                            key=f"url_input_{v}_{i+1}",
                        )
                        if url_input.strip():
                            job_urls_list.append(url_input.strip())

        st.write("")
        col_btn1, col_btn2, col_btn3 = st.columns([1, 2, 1])
        with col_btn2:
            run_multi = st.button("🎯 Analyser toutes les URLs", type="primary", use_container_width=True, key="run_multi")

        if run_multi:
            if uploaded_cv is None:
                st.error("⚠️ Veuillez importer votre CV (PDF) en haut de la page.")
            elif not job_urls_list:
                st.error("⚠️ Veuillez saisir au moins une URL.")
            else:
                validated_urls, invalid_urls = [], []
                for u in job_urls_list:
                    nu = normalize_url(u)
                    if is_valid_url(nu):
                        validated_urls.append(nu)
                    else:
                        invalid_urls.append(u)

                if invalid_urls:
                    st.error(f"⚠️ URLs invalides : {', '.join(invalid_urls[:3])}")
                else:
                    st.session_state.multi_results = []
                    progress_bar = st.progress(0)
                    status_text = st.empty()

                    for idx, job_url in enumerate(validated_urls):
                        status_text.text(f"🔍 Analyse de l'offre {idx+1}/{len(validated_urls)}")
                        progress_bar.progress((idx + 1) / len(validated_urls))

                        try:
                            r = call_match(
                                API_BASE,
                                uploaded_cv.getvalue(),
                                uploaded_cv.name,
                                job_url,
                                email=email_multi.strip() if (consent_multi and email_multi) else None,
                                consent=consent_multi,
                                trigger_agent=False,
                            )
                            r["job_url"] = job_url
                            st.session_state.multi_results.append(r)
                        except Exception as e:
                            st.warning(f"⚠️ Erreur pour {job_url}: {e}")

                    progress_bar.empty()
                    status_text.empty()

                    if st.session_state.multi_results:
                        st.success(f"✅ {len(st.session_state.multi_results)} offre(s) analysée(s) !")
                        if consent_multi and email_multi:
                            try:
                                best = max(st.session_state.multi_results, key=lambda x: x.get("score_percent", 0))
                                call_agent_trigger(
                                    API_BASE,
                                    best.get("job_url", ""),
                                    best.get("score_percent", 0),
                                    email_multi.strip(),
                                    consent_multi,
                                )
                            except Exception as e:
                                st.warning(f"⚠️ Impossible de déclencher l'agent IA : {e}")
                    else:
                        st.error("❌ Aucune offre n'a pu être analysée.")

        # =========================
        # AFFICHAGE DES RÉSULTATS MULTI-URLs
        # =========================
        if st.session_state.multi_results:
            st.write("")
            st.markdown("<h3>📊 Résultats comparatifs</h3>", unsafe_allow_html=True)

            results_sorted = sorted(st.session_state.multi_results, key=lambda x: x.get("score_percent", 0), reverse=True)

            avg_score = sum(r.get("score_percent", 0) for r in results_sorted) / len(results_sorted)
            max_score = max(r.get("score_percent", 0) for r in results_sorted)
            excellent_matches = sum(1 for r in results_sorted if r.get("score_percent", 0) >= 80)

            k1, k2, k3 = st.columns(3, gap="large")
            with k1:
                st.markdown(
                    f"""
                    <div class="kpi">
                      <div class="kpi-label">Score moyen</div>
                      <div class="kpi-value">{avg_score:.1f}%</div>
                      <div class="progress"><div class="progress-bar" style="width:{avg_score}%;"></div></div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            with k2:
                st.markdown(
                    f"""
                    <div class="kpi">
                      <div class="kpi-label">Meilleur match</div>
                      <div class="kpi-value">{max_score:.1f}%</div>
                      <div class="progress"><div class="progress-bar" style="width:{max_score}%;"></div></div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            with k3:
                st.markdown(
                    f"""
                    <div class="kpi">
                      <div class="kpi-label">Excellents matchs</div>
                      <div class="kpi-value">{excellent_matches}</div>
                      <div style="margin-top:12px; font-size:13px; color: var(--text-secondary);">
                        sur {len(results_sorted)} offres
                      </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            st.write("")
            for idx, r in enumerate(results_sorted, 1):
                score = r.get("score_percent", 0)
                cosine = r.get("cosine", r.get("cosine_similarity", 0))
                job_url = r.get("job_url", "#")

                if score >= 80:
                    badge_icon, badge_text, badge_color = "🔥", "Excellent", "#10b981"
                elif score >= 60:
                    badge_icon, badge_text, badge_color = "✨", "Bon", "#f59e0b"
                else:
                    badge_icon, badge_text, badge_color = "💡", "À considérer", "#6366f1"

                st.markdown(
                    f"""
                    <div class="card" style="margin-bottom: 14px; border-left: 4px solid {badge_color};">
                      <div style="display:flex; justify-content:space-between; gap:16px;">
                        <div style="flex:1;">
                          <div style="color: var(--primary); font-size: 14px; font-weight: 600; margin-bottom: 8px;">#{idx}</div>
                          <div style="font-size: 13px; color: var(--text-secondary); word-break: break-all;">
                            🔗 <a href="{job_url}" target="_blank" style="color: var(--primary); text-decoration: none;">{job_url[:60]}...</a>
                          </div>
                        </div>
                        <div style="text-align:right; min-width: 120px;">
                          <div style="font-weight:800; font-size:24px; color: {badge_color};">{badge_icon} {score:.1f}%</div>
                          <div style="font-size: 12px; color: {badge_color}; font-weight: 600;">{badge_text}</div>
                          <div style="font-size: 11px; color: var(--text-secondary); margin-top: 6px;">
                            Similarité: {cosine if isinstance(cosine, str) else f"{cosine:.3f}"}
                          </div>
                        </div>
                      </div>
                      <div class="progress" style="margin-top: 12px;"><div class="progress-bar" style="width:{score}%; background-color: {badge_color};"></div></div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            st.write("")
            col_r1, col_r2, col_r3 = st.columns([1, 2, 1])
            with col_r2:
                if st.button("🔄 Nouvelle analyse Multi-URLs", type="secondary", use_container_width=True, key="reset_multi"):
                    st.session_state.multi_results = []
                    st.session_state.num_urls = 1
                    st.session_state.form_version += 1
                    st.rerun()

    # =========================
    # TAB 3 : SINGLE URL (optionnel, pour compatibilité)
    # =========================
    with tab3:
        st.markdown(
            """
            <div class="card">
              <div class="card-title">Analyse d'une offre spécifique</div>
              <div class="card-helper">Analysez en détail une seule offre d'emploi</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        single_url = st.text_input(
            "URL de l'offre",
            placeholder="https://www.linkedin.com/jobs/view/...",
            key="single_url_input"
        )

        # Section Email optionnel et Consentement
        st.write("")
        st.markdown(
            """
            <div class="card" style="background: linear-gradient(135deg, rgba(99, 102, 241, 0.03) 0%, rgba(236, 72, 153, 0.03) 100%);">
              <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 12px;">
                <h3 style="font-family: 'Space Grotesk', sans-serif; font-size: 18px; margin: 0; color: var(--text-primary);">
                  Suivi de candidature (Optionnel)
                </h3>
              </div>
              <p style="color: var(--text-secondary); font-size: 14px; line-height: 1.6; margin-bottom: 16px;">
                Recevez des conseils personnalisés et aidez-nous à améliorer notre IA en partageant vos résultats.
              </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        email_single = st.text_input(
            "Votre adresse email (optionnel)",
            placeholder="exemple@email.com",
            help="Pour recevoir des conseils et améliorer notre modèle",
            key="email_single_input",
        )
        
        consent_single = st.checkbox(
            "J'accepte d'être contacté par email pour le suivi de mes candidatures et l'amélioration du modèle IA",
            help="Votre participation est volontaire et vos données resteront confidentielles",
            key="consent_single_checkbox",
        )

        st.write("")

        if st.button("🎯 Analyser cette offre", type="primary", use_container_width=True, key="analyze_single"):
            if not uploaded_cv:
                st.error("⚠️ Veuillez importer votre CV en haut de la page.")
            elif not single_url.strip():
                st.error("⚠️ Veuillez saisir une URL.")
            else:
                normalized_url = normalize_url(single_url.strip())
                if is_valid_url(normalized_url):
                    with st.spinner("🔍 Analyse en cours..."):
                        try:
                            result = call_match(
                                API_BASE,
                                uploaded_cv.getvalue(),
                                uploaded_cv.name,
                                normalized_url,
                                email=email_single.strip() if (consent_single and email_single) else None,
                                consent=bool(consent_single),
                            )
                            st.session_state.single_result = result
                        except Exception as e:
                            st.error(f"❌ Erreur lors de l'analyse: {e}")
                else:
                    st.error("⚠️ URL invalide")

        if st.session_state.get("single_result"):
            result = st.session_state.single_result
            score = float(result.get("score_percent", 0))
            cosine = result.get("cosine", 0)
            is_match = bool(result.get("is_match", False))
            threshold = float(result.get("threshold", 0.5))
            model_version = result.get("model_version", "—")

            if score >= 80:
                badge = "🔥 Excellent"
                border = "#10b981"
            elif score >= 60:
                badge = "✨ Bon"
                border = "#f59e0b"
            else:
                badge = "💡 À considérer"
                border = "#6366f1"

            st.markdown(
                f"""
                <div class="card" style="border:2px solid {border};">
                  <div style="display:flex; justify-content:space-between; gap:16px;">
                    <div>
                      <h3 style="margin:0;">✅ Analyse terminée</h3>
                      <div style="font-size:14px; color:var(--text-secondary);">
                        Modèle : <b>{model_version}</b> • Seuil : <b>{threshold:.2f}</b>
                      </div>
                      <div style="margin-top:8px;">
                        <span style="padding:6px 12px; border-radius:999px;
                                    background:rgba(99,102,241,0.08);
                                    font-weight:600; font-size:12px;">
                          {badge}
                        </span>
                      </div>
                    </div>
                  </div>

                  <div class="progress" style="margin-top:14px;">
                    <div class="progress-bar" style="width:{score}%;"></div>
                  </div>

                  <div style="margin-top:12px; font-size:13px; color:var(--text-secondary);">
                    Cosine : {cosine:.4f} • Agent IA : {"Non" if not result.get("agent_triggered") else "Oui"}
                  </div>
                </div>
                """,
                unsafe_allow_html=True
            )


# =========================
# AUTRES PAGES
# =========================

# --- PAGE AGENT IA ---
elif st.session_state.current_page == "agent":
    st.markdown('<div class="section">', unsafe_allow_html=True)
    st.markdown("<h2> Agent IA Intelligent</h2>", unsafe_allow_html=True)
    st.markdown(
        """
        <p class="section-subtitle">
          Un système d'apprentissage continu intégré à la plateforme qui s'améliore grâce à vos retours. 
          L'agent collecte vos résultats de candidature pour affiner ses prédictions et vous offrir 
          des recommandations toujours plus pertinentes.
        </p>
        """,
        unsafe_allow_html=True
    )

    # Section "Comment ça marche"
    st.write("")
    st.markdown("<h3 style='font-family: Space Grotesk, sans-serif; font-size: 28px; margin-bottom: 32px;'> Principe de l'Apprentissage Continu</h3>", unsafe_allow_html=True)
    
    st.markdown(
        """
        <div class="card" style="margin-bottom: 32px;">
          <p style="color: var(--text-secondary); font-size: 16px; line-height: 1.8; margin-bottom: 20px;">
            Notre Agent IA utilise une <strong>boucle d\'amélioration continue (Human-in-the-Loop)</strong> qui s\'appuie sur 
            vos retours réels pour affiner constamment ses prédictions. Chaque fois qu'un candidat partage le résultat 
            de sa candidature (entretien obtenu ou non), le système collecte ces données et ré-entraîne le modèle ML 
            pour améliorer la précision des futurs matchings.
          </p>
          
          <div style="background: linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(236, 72, 153, 0.1) 100%); 
                      padding: 20px; border-radius: 12px; border-left: 4px solid var(--primary);">
            <strong style="color: var(--primary); font-size: 15px;"> Cycle d'Amélioration Continue</strong>
            <p style="color: var(--text-secondary); font-size: 14px; line-height: 1.7; margin: 12px 0 0 0;">
              <strong>Analyse initiale</strong> → <strong>Score de matching</strong> → <strong>Candidature</strong> → 
              <strong>Suivi par email</strong> → <strong>Retour utilisateur</strong> → <strong>Ré-entraînement du modèle</strong> → 
              <strong>Prédictions améliorées</strong>
            </p>
          </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Fonctionnalités principales
    st.markdown("<h3 style='font-family: Space Grotesk, sans-serif; font-size: 28px; margin-bottom: 32px;'> Fonctionnalités de l'Agent IA</h3>", unsafe_allow_html=True)
    
    feat1, feat2 = st.columns(2, gap="large")
    
    with feat1:
        st.markdown(
            """
            <div class="card">
              <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 16px;">
                <div style="width: 48px; height: 48px; border-radius: 12px; background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%); 
                            display: flex; align-items: center; justify-content: center; font-size: 24px;">💬</div>
                <h3 style="font-family: 'Space Grotesk', sans-serif; font-size: 20px; margin: 0;">Analyse Intelligente</h3>
              </div>
              <p style="color: var(--text-secondary); font-size: 15px; line-height: 1.7; margin-bottom: 16px;">
                L'agent analyse en profondeur la compatibilité entre votre profil et l'offre grâce à :
              </p>
              <ul style="color: var(--text-secondary); font-size: 14px; line-height: 1.8; margin-left: 20px;">
                <li><strong>Embeddings BERT</strong> pour une compréhension sémantique du CV et de l'offre</li>
                <li><strong>Similarité cosinus</strong> pour mesurer la proximité des profils</li>
                <li><strong>Modèle ML supervisé</strong> pour prédire vos chances de succès</li>
                <li><strong>Score de compatibilité</strong> précis et explicable</li>
              </ul>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.write("")
        
        st.markdown(
            """
            <div class="card">
              <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 16px;">
                <div style="width: 48px; height: 48px; border-radius: 12px; background: linear-gradient(135deg, #ec4899 0%, #f43f5e 100%); 
                            display: flex; align-items: center; justify-content: center; font-size: 24px;">📧</div>
                <h3 style="font-family: 'Space Grotesk', sans-serif; font-size: 20px; margin: 0;">Suivi Automatisé</h3>
              </div>
              <p style="color: var(--text-secondary); font-size: 15px; line-height: 1.7; margin-bottom: 12px;">
                Le système vous accompagne après votre candidature en envoyant automatiquement des emails de suivi :
              </p>
              <ul style="color: var(--text-secondary); font-size: 14px; line-height: 1.8; margin-left: 20px;">
                <li>Email envoyé quelques semaines après votre candidature</li>
                <li>Question simple : "Avez-vous obtenu un entretien ?"</li>
                <li>Collecte des retours pour améliorer le modèle</li>
                <li>Respect de votre vie privée et confidentialité garantie</li>
              </ul>
              <div style="background: var(--bg-main); padding: 12px; border-radius: 8px; margin-top: 16px; font-size: 13px; color: var(--text-secondary);">
                <strong> Important :</strong> Vous devez donner votre consentement explicite lors de l\'analyse pour recevoir ces emails de suivi.
              </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with feat2:
        st.markdown(
            """
            <div class="card">
              <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 16px;">
                <div style="width: 48px; height: 48px; border-radius: 12px; background: linear-gradient(135deg, #10b981 0%, #059669 100%); 
                            display: flex; align-items: center; justify-content: center; font-size: 24px;">✍️</div>
                <h3 style="font-family: 'Space Grotesk', sans-serif; font-size: 20px; margin: 0;">Lettres de Motivation IA</h3>
              </div>
              <p style="color: var(--text-secondary); font-size: 15px; line-height: 1.7; margin-bottom: 16px;">
                Génération automatique de lettres de motivation <strong>ultra-personnalisées</strong> basées sur :
              </p>
              <ul style="color: var(--text-secondary); font-size: 14px; line-height: 1.8; margin-left: 20px;">
                <li>Votre profil et expériences (extraits du CV)</li>
                <li>Les exigences spécifiques de l'offre d'emploi</li>
                <li>Le score de compatibilité calculé</li>
                <li>Les recommandations de l\'analyse ML</li>
              </ul>
              <div style="background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(5, 150, 105, 0.1) 100%); 
                          padding: 16px; border-radius: 12px; margin-top: 16px; text-align: center;">
                <div style="font-size: 24px; font-weight: 700; color: #10b981; font-family: 'Space Grotesk', sans-serif;">100%</div>
                <div style="color: var(--text-secondary); font-size: 13px; margin-top: 4px;">Personnalisées et contextuelles</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        st.write("")
        
        st.markdown(
            """
            <div class="card">
              <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 16px;">
                <div style="width: 48px; height: 48px; border-radius: 12px; background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%); 
                            display: flex; align-items: center; justify-content: center; font-size: 24px;">🔄</div>
                <h3 style="font-family: 'Space Grotesk', sans-serif; font-size: 20px; margin: 0;">Amélioration Continue</h3>
              </div>
              <p style="color: var(--text-secondary); font-size: 15px; line-height: 1.7; margin-bottom: 12px;">
                Grâce aux retours des utilisateurs, le modèle s'améliore constamment :
              </p>
              <ul style="color: var(--text-secondary); font-size: 14px; line-height: 1.8; margin-left: 20px;">
                <li>Collecte des résultats réels (entretien obtenu ou non)</li>
                <li>Création d'un dataset de Ground Truth enrichi</li>
                <li>Ré-entraînement automatique du modèle ML</li>
                <li>Prédictions de plus en plus précises au fil du temps</li>
              </ul>
              <div style="background: linear-gradient(135deg, rgba(245, 158, 11, 0.1) 0%, rgba(217, 119, 6, 0.1) 100%); 
                          padding: 16px; border-radius: 12px; margin-top: 16px; text-align: center;">
                <div style="font-size: 20px; font-weight: 700; color: #f59e0b; font-family: 'Space Grotesk', sans-serif;">Seuil : 10 feedbacks</div>
                <div style="color: var(--text-secondary); font-size: 13px; margin-top: 4px;">Pour déclencher le ré-entraînement</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    
    # Workflow de l'agent
    st.write("")
    st.write("")
    st.markdown("<h3 style='font-family: Space Grotesk, sans-serif; font-size: 28px; margin-bottom: 32px;'> Workflow de l'Apprentissage Continu</h3>", unsafe_allow_html=True)
    components.html(
    """
    <style>
    .card {
      background: white;
      border-radius: 16px;
      padding: 24px;
      box-shadow: 0 10px 25px rgba(0,0,0,0.06);
      font-family: sans-serif;
    }

    .timeline {
      position: relative;
      padding-left: 48px;
      margin-top: 16px;
    }

    .timeline::before {
      content: "";
      position: absolute;
      left: 20px;
      top: 0;
      bottom: 0;
      border-left: 2px dashed #e5e7eb;
    }

    .step {
      display: flex;
      align-items: flex-start;
      gap: 16px;
      margin-bottom: 24px;
    }

    .badge {
      width: 40px;
      height: 40px;
      border-radius: 50%;
      color: white;
      font-weight: 700;
      font-size: 18px;
      display: flex;
      align-items: center;
      justify-content: center;
      position: absolute;
      left: 0;
    }

    .text strong {
      font-size: 16px;
      color: #111827;
    }

    .text p {
      font-size: 14px;
      color: #6b7280;
      margin-top: 8px;
      line-height: 1.6;
    }
    </style>

    <div class="card">
      <h3>Workflow de l'Apprentissage Continu</h3>

      <div class="timeline">

        <div class="step">
          <div class="badge" style="background:#6366f1;">1</div>
          <div class="text">
            <strong>Analyse Initiale</strong>
            <p>Vous uploadez votre CV et l'URL de l'offre. Le système génère des embeddings BERT.</p>
          </div>
        </div>

        <div class="step">
          <div class="badge" style="background:#ec4899;">2</div>
          <div class="text">
            <strong>Consentement & Stockage</strong>
            <p>Vous acceptez le stockage sécurisé des embeddings et de l'email.</p>
          </div>
        </div>

        <div class="step">
          <div class="badge" style="background:#10b981;">3</div>
          <div class="text">
            <strong>Candidature & Suivi Automatique</strong>
            <p>Un email automatique vous demande si vous avez obtenu un entretien.</p>
          </div>
        </div>

        <div class="step">
          <div class="badge" style="background:#f59e0b;">4</div>
          <div class="text">
            <strong>Collecte des Retours</strong>
            <p>Les réponses servent de vérité terrain pour améliorer le modèle.</p>
          </div>
        </div>

        <div class="step">
          <div class="badge" style="background:#8b5cf6;">5</div>
          <div class="text">
            <strong>Ré-entraînement</strong>
            <p>Le modèle est ré-entraîné automatiquement tous les 10 feedbacks.</p>
          </div>
        </div>

        <div class="step">
          <div class="badge" style="background:#ec4899;">6</div>
          <div class="text">
            <strong>Amélioration Continue</strong>
            <p>Chaque retour améliore la précision des prédictions.</p>
          </div>
        </div>

      </div>
    </div>
    """,
    height=800
    )
    
    # Technologies utilisées
    st.write("")
    st.write("")
    st.markdown("<h3 style='font-family: Space Grotesk, sans-serif; font-size: 28px; margin-bottom: 32px;'> Technologies & Modèles</h3>", unsafe_allow_html=True)
    
    tech1, tech2, tech3 = st.columns(3, gap="large")
    
    with tech1:
        st.markdown(
            """
            <div class="card" style="text-align: center; height: 100%;">
              <div style="font-size: 48px; margin-bottom: 16px;">🧠</div>
              <h4 style="font-family: 'Space Grotesk', sans-serif; font-size: 18px; margin-bottom: 12px;">BERT Embeddings</h4>
              <p style="color: var(--text-secondary); font-size: 14px; line-height: 1.6;">
                Modèle pré-entraîné pour extraire des représentations sémantiques riches de vos CV et des offres d'emploi.
              </p>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with tech2:
        st.markdown(
            """
            <div class="card" style="text-align: center; height: 100%;">
              <div style="font-size: 48px; margin-bottom: 16px;">📊</div>
              <h4 style="font-family: 'Space Grotesk', sans-serif; font-size: 18px; margin-bottom: 12px;">ML Supervisé</h4>
              <p style="color: var(--text-secondary); font-size: 14px; line-height: 1.6;">
                Random Forest / Logistic Regression pour transformer la similarité sémantique en score de compatibilité précis.
              </p>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with tech3:
        st.markdown(
            """
            <div class="card" style="text-align: center; height: 100%;">
              <div style="font-size: 48px; margin-bottom: 16px;">💬</div>
              <h4 style="font-family: 'Space Grotesk', sans-serif; font-size: 18px; margin-bottom: 12px;">GenAI (LLM)</h4>
              <p style="color: var(--text-secondary); font-size: 14px; line-height: 1.6;">
                Modèles de langage génératifs pour expliquer les résultats et créer du contenu personnalisé contextuel.
              </p>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    # CTA - Coming Soon
    st.write("")
    st.write("")
    st.markdown(
        """
        <div style="background: linear-gradient(135deg, rgba(99, 102, 241, 0.05) 0%, rgba(236, 72, 153, 0.05) 100%); 
                    border-radius: 20px; padding: 48px 32px; text-align: center; border: 1px solid var(--border);">
          <h3 style="font-family: 'Space Grotesk', sans-serif; font-size: 32px; margin-bottom: 16px; color: var(--text-primary);">
            Système Actif
          </h3>
          <p style="color: var(--text-secondary); font-size: 18px; margin-bottom: 0; max-width: 700px; margin-left: auto; margin-right: auto;">
            Le système d'apprentissage continu est déjà intégré à la plateforme ! Lorsque vous effectuez une analyse de matching, 
            vous pouvez choisir de participer à l\'amélioration du modèle en acceptant d\'être contacté par email pour partager 
            vos résultats de candidature.
          </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    st.markdown("</div>", unsafe_allow_html=True)


# --- PAGE ÉQUIPE ---
elif st.session_state.current_page == "about":
    st.markdown('<div class="section">', unsafe_allow_html=True)
    st.markdown("<h2> Notre équipe</h2>", unsafe_allow_html=True)
    st.markdown(
        """
        <p class="section-subtitle">
          Nous sommes cinq étudiantes en Master 2 Data Science à l'Université Lyon 1, passionnées par l'IA et le Machine Learning.
        </p>
        """,
        unsafe_allow_html=True
    )

    team = [
        ("Mariama DIOP", "MD", "https://github.com/mardiop07", "https://www.linkedin.com/in/mariama-f-s-diop/"),
        ("Nassime SAIL", "NS", "#", "https://www.linkedin.com/in/nassima-s-47915419a/"),
        ("Sonia HADJAB", "SH", "#", "https://www.linkedin.com/in/sonia-hadjab-173b07259/"),
        ("Martina AGÜERA", "MA", "https://github.com/marti1310", "https://www.linkedin.com/in/martina-ag%C3%BCera-3a1683323/"),
        ("Nysrine DIRA", "ND", "https://forge.univ-lyon1.fr/p1920112", "https://www.linkedin.com/in/nysrine-d-a00b74213/"),
    ]

    cols = st.columns(3, gap="large")
    for idx, (name, initials, git, li) in enumerate(team):
        with cols[idx % 3]:
            git_link = f'<a href="{git}" target="_blank" class="team-link">GitHub</a>' if git != "#" else '<span class="team-link" style="opacity: 0.3;">GitHub</span>'
            st.markdown(
                f"""
                <div class="team-card">
                  <div class="team-avatar">{initials}</div>
                  <div class="team-name">{name}</div>
                  <div class="team-links">
                    {git_link}
                    <a href="{li}" target="_blank" class="team-link">LinkedIn</a>
                  </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            st.write("")

    st.markdown("</div>", unsafe_allow_html=True)


# --- FOOTER ---
st.markdown(
    """
    <div class="footer">
      <p style="margin: 0 0 8px 0; font-size: 16px; font-weight: 600; color: var(--text-primary);">Career Matching</p>
      <p>Projet MLOps • M2 Data Science • Université Lyon 1</p>
      <p style="font-size: 13px;">© 2026</p>
    </div>
    """,
    unsafe_allow_html=True
)
