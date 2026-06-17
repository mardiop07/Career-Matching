"""
Entraînement et sauvegarde du modèle baseline (Logistic Regression)

Ce script :
- charge le dataset ref_data.csv
- entraîne un modèle de classification simple (baseline)
- évalue ses performances
- sauvegarde :
    - le modèle entraîné
    - les métriques associées
    - les informations utiles au suivi MLOps

Ce modèle servira de référence pour :
- le déploiement dans l’API
- le monitoring (Evidently)
- la comparaison avec de futurs modèles améliorés
"""

import json
import joblib
import pandas as pd
from datetime import datetime

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    classification_report,
    balanced_accuracy_score
)

# =========================
# Chargement des données
# =========================
DATA_PATH = "data/ref_data.csv"
ARTIFACTS_DIR = "artifacts"

df = pd.read_csv(DATA_PATH)

X = df.drop(columns=["label"])
y = df["label"]

# =========================
# Split train / test
# =========================
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    stratify=y,
    random_state=42
)

# =========================
# Modèle baseline
# =========================
model = LogisticRegression(
    class_weight="balanced",
    max_iter=1000,
    solver="liblinear",
    random_state=42
)

model.fit(X_train, y_train)

# =========================
# Évaluation
# =========================
y_pred = model.predict(X_test)

report = classification_report(y_test, y_pred, output_dict=True)
balanced_acc = balanced_accuracy_score(y_test, y_pred)

# =========================
# Sauvegarde du modèle
# =========================
model_path = f"{ARTIFACTS_DIR}/baseline_logreg.joblib"
joblib.dump(model, model_path)

# =========================
# Sauvegarde des métadonnées
# =========================
metadata = {
    "model_name": "LogisticRegression (baseline)",
    "date": datetime.now().isoformat(),
    "n_samples": int(len(df)),
    "n_features": int(X.shape[1]),
    "metrics": {
        "balanced_accuracy": balanced_acc,
        "precision_1": report["1"]["precision"],
        "recall_1": report["1"]["recall"],
        "f1_1": report["1"]["f1-score"]
    }
}

metadata_path = f"{ARTIFACTS_DIR}/baseline_logreg_metadata.json"
with open(metadata_path, "w") as f:
    json.dump(metadata, f, indent=4)

print("Modèle sauvegardé :", model_path)
print("Métadonnées sauvegardées :", metadata_path)
print("Balanced accuracy :", balanced_acc)
