# scripts/build_ref_data.py

"""
Pipeline HYBRIDE – Construction du dataset de référence (ref_data.csv)

Ce script génère le jeu de données numérique utilisé pour :
- l’entraînement du modèle de matching CV ↔ offre
- le monitoring (Evidently)
- la comparaison avec les données de production

Pipeline appliqué à chaque couple (CV, offre) :
1. Embedding BERT du CV (Sentence-BERT)
2. Embedding BERT de l’offre
3. Concaténation des deux embeddings
4. Ajout du label (0 = non-match, 1 = match)
5. Sauvegarde dans un fichier CSV exploitable par un modèle ML classique
"""

import os
import pandas as pd
import numpy as np

from features import CVJobEmbedder

# =========================
# Chemins des fichiers
# =========================
CV_DIR = "data/raw/cvs"
JOBS_PATH = "data/raw/jobs.csv"
LABELS_PATH = "data/raw/labels.csv"
OUTPUT_PATH = "data/ref_data.csv"


def load_cvs(cv_dir):
    """Charge tous les CV texte dans un dictionnaire"""
    cvs = {}
    for filename in os.listdir(cv_dir):
        if filename.endswith(".txt"):
            cv_id = filename.replace(".txt", "")
            with open(os.path.join(cv_dir, filename), "r", encoding="utf-8") as f:
                cvs[cv_id] = f.read()
    return cvs


def main():
    print("Chargement des données...")
    cvs = load_cvs(CV_DIR)
    jobs = pd.read_csv(JOBS_PATH)
    labels = pd.read_csv(LABELS_PATH)

    # Initialisation du modèle d'embedding BERT
    embedder = CVJobEmbedder()

    rows = []

    print("Génération des features...")
    for _, row in labels.iterrows():
        cv_id = row["cv_id"]
        job_id = row["job_id"]
        label = row["label"]

        # Récupération des textes
        cv_text = cvs[cv_id]
        job_text = jobs.loc[jobs["job_id"] == job_id, "job_description"].values[0]

        # Transformation texte → vecteur numérique
        features = embedder.embed_pair(cv_text, job_text)

        # Construction d’une ligne du dataset
        data_row = {f"f_{i}": features[i] for i in range(len(features))}
        data_row["label"] = label

        rows.append(data_row)

    # Sauvegarde du dataset final
    df = pd.DataFrame(rows)
    df.to_csv(OUTPUT_PATH, index=False)

    print(f"ref_data.csv créé : {df.shape}")
    print(f"Sauvegardé dans : {OUTPUT_PATH}")


if __name__ == "__main__":
    main()