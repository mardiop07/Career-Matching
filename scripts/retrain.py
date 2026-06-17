import pandas as pd
import numpy as np
import joblib
import json
import os
import sys
from datetime import datetime
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, recall_score, precision_score, f1_score

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from scripts.features import CVJobEmbedder
from scripts.feedback_manager import load_feedback_data

# --- CONFIGURATION ---
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIFACTS_DIR = os.path.join(BASE_DIR, 'artifacts')
DATA_DIR = os.path.join(BASE_DIR, 'data')

CV_DIR = os.path.join(DATA_DIR, 'raw', 'cvs')       
JOBS_PATH = os.path.join(DATA_DIR, 'raw', 'jobs.csv') 

MODEL_PATH = os.path.join(ARTIFACTS_DIR, 'baseline_logreg.joblib')
METADATA_PATH = os.path.join(ARTIFACTS_DIR, 'baseline_logreg_metadata.json')
REF_DATA_PATH = os.path.join(DATA_DIR, 'ref_data.csv') 

CUSTOM_THRESHOLD = 0.3

# --- FONCTIONS UTILITAIRES ---

def load_cv_text(cv_id):
    """Retrouve le texte d'un CV à partir de son ID"""
    path = os.path.join(CV_DIR, f"{cv_id}.txt")
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            return f.read()
    return "" # Retourne vide si pas trouvé

def load_metadata():
    if os.path.exists(METADATA_PATH):
        with open(METADATA_PATH, 'r') as f:
            return json.load(f)
    return {}

def save_metadata(metadata):
    with open(METADATA_PATH, 'w') as f:
        json.dump(metadata, f, indent=4)


# --- FONCTION PRINCIPALE ---

def run_retraining():
    print("\n [MLOps] Démarrage du pipeline de ré-entraînement...")

    # 1. CHARGEMENT DES FEEDBACKS (ID + 0/1)
    df_feedback = load_feedback_data()
    
    if df_feedback.empty:
        print(" Pas de nouvelles données de feedback. Annulation.")
        return
    print(f"   -> {len(df_feedback)} retours utilisateurs (0/1) récupérés.")

    # 2. CHARGEMENT DES DONNÉES SOURCES (POUR LE LOOKUP)
    try:
        df_jobs_source = pd.read_csv(JOBS_PATH)
    except FileNotFoundError:
        print(f" Erreur : Impossible de trouver {JOBS_PATH} pour retrouver les textes.")
        return

    # 3. RECONSTRUCTION DES FEATURES (TEXTE -> VECTEUR)
    print("   -> Initialisation de BERT pour vectoriser les feedbacks...")
    embedder = CVJobEmbedder()
    
    X_new_list = []
    y_new_list = []
    
    valid_count = 0
    
    for _, row in df_feedback.iterrows():
        cv_id = row['cv_id']
        job_id = row['job_id']
        outcome = row['actual_outcome']
        
        # A. Retrouver le texte du CV
        txt_cv = load_cv_text(cv_id)
        
        # B. Retrouver le texte du Job
        try:
            job_row = df_jobs_source[df_jobs_source['job_id'].astype(str) == str(job_id)]
        except KeyError:
            continue # Si la colonne job_id n'existe pas

        if not job_row.empty and txt_cv:
            txt_job = job_row.iloc[0]['job_description']
            
            # C. Vectorisation
            vector = embedder.embed_pair(txt_cv, txt_job)
            
            X_new_list.append(vector)
            y_new_list.append(outcome)
            valid_count += 1
        else:
            print(f"      Ignoré : Texte introuvable pour {cv_id} / {job_id}")

    if valid_count == 0:
        print(" Aucun feedback valide (textes introuvables). Arrêt.")
        return

    X_feedback = np.array(X_new_list)
    y_feedback = np.array(y_new_list)
    print(f"   -> {valid_count} feedbacks vectorisés avec succès.")

    # 4. CHARGEMENT DE L'HISTORIQUE
    if os.path.exists(REF_DATA_PATH):
        df_ref = pd.read_csv(REF_DATA_PATH)
        # On prend toutes les colonnes qui commencent par 'f_'
        feature_cols = [c for c in df_ref.columns if c.startswith('f_')]
        X_ref = df_ref[feature_cols].values
        y_ref = df_ref['label'].values
        print(f"   -> {len(df_ref)} données historiques chargées.")
    else:
        print(" ref_data.csv absent. On entraîne uniquement sur le feedback.")
        X_ref = np.empty((0, 769))
        y_ref = np.array([])

    # 5. FUSION
    if len(X_ref) > 0:
        X_final = np.concatenate([X_ref, X_feedback], axis=0)
        y_final = np.concatenate([y_ref, y_feedback], axis=0)
    else:
        X_final = X_feedback
        y_final = y_feedback

    # 6. ENTRAÎNEMENT
    print("   -> Entraînement du modèle...")
    model = LogisticRegression(max_iter=1000, random_state=42)
    model.fit(X_final, y_final)

    # 7. METADATA & SAUVEGARDE
    y_pred = (model.predict_proba(X_final)[:, 1] >= CUSTOM_THRESHOLD).astype(int)
    
    meta = load_metadata()
    new_version = f"v1.{len(df_feedback)}-retrained"
    
    meta.update({
        "model_version": new_version,
        "date": datetime.now().isoformat(),
        "n_samples": int(X_final.shape[0]),
        "notes": "Retraining automatique Human-in-the-Loop",
        "metrics_at_threshold": {
            "threshold": CUSTOM_THRESHOLD,
            "accuracy": float(accuracy_score(y_final, y_pred)),
            "f1": float(f1_score(y_final, y_pred, zero_division=0))
        }
    })

    joblib.dump(model, MODEL_PATH)
    save_metadata(meta)
    
    print(f" [MLOps] Modèle mis à jour : {MODEL_PATH}")
    print("-------------------------------------------------------")

if __name__ == "__main__":
    run_retraining()