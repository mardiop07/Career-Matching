# scripts/test_features.py
# Ce fichier est pour tester si l'embedding BERT et la STS marche 

from features import CVJobEmbedder

# Initialisation de l'embedder
embedder = CVJobEmbedder()

cv_text = "Étudiante en data science avec expérience en Python, machine learning et NLP."
job_text = "Stage data science en machine learning et traitement du langage naturel."

# Génération des features
features = embedder.embed_pair(cv_text, job_text)

print("Taille du vecteur :", features.shape)
print("Dernière valeur (similarité CV ↔ offre) :", features[-1])
