"""
Évaluation de différents seuils de décision pour le modèle baseline

Objectif :
- analyser l'impact du seuil sur les métriques
- privilégier le recall de la classe "match" (label = 1)
- choisir un seuil métier plutôt qu'un seuil arbitraire (0.5)

Ce script :
- charge le modèle entraîné
- calcule les probabilités
- teste plusieurs seuils
- affiche recall, precision et balanced accuracy
"""

import joblib
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    classification_report,
    balanced_accuracy_score
)

# =========================
# Chargement des données
# =========================
DATA_PATH = "data/ref_data.csv"
MODEL_PATH = "artifacts/baseline_logreg.joblib"

df = pd.read_csv(DATA_PATH)

X = df.drop(columns=["label"])
y = df["label"]

# Même split que l'entraînement
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    stratify=y,
    random_state=42
)

# =========================
# Chargement du modèle
# =========================
model = joblib.load(MODEL_PATH)

# Probabilités pour la classe 1
y_proba = model.predict_proba(X_test)[:, 1]

# =========================
# Test de plusieurs seuils
# =========================
thresholds = [0.2, 0.3, 0.4, 0.5]

print("\n=== Évaluation par seuil ===\n")

for t in thresholds:
    y_pred = (y_proba >= t).astype(int)

    report = classification_report(y_test, y_pred, output_dict=True)
    bal_acc = balanced_accuracy_score(y_test, y_pred)

    print(f"--- Seuil = {t} ---")
    print(f"Recall (classe 1)    : {report['1']['recall']:.3f}")
    print(f"Precision (classe 1) : {report['1']['precision']:.3f}")
    print(f"F1 (classe 1)        : {report['1']['f1-score']:.3f}")
    print(f"Balanced accuracy    : {bal_acc:.3f}\n")
