# scripts/features.py

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class CVJobEmbedder:
    """
    Pipeline HYBRIDE :
    - Embedding BERT du CV
    - Embedding BERT de l’offre
    - Similarité cosine CV ↔ offre
    - Concaténation en un vecteur de features
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        # Chargement du modèle BERT 
        self.model = SentenceTransformer(model_name)

    def embed_pair(self, cv_text: str, job_text: str) -> np.ndarray:
        """
        Prend un CV et une offre (texte)
        Retourne un vecteur de features (numpy array)
        """

        # Embeddings BERT
        emb_cv = self.model.encode(cv_text, normalize_embeddings=True)
        emb_job = self.model.encode(job_text, normalize_embeddings=True)

        # Similarité sémantique (cosine similarity)
        similarity = cosine_similarity([emb_cv], [emb_job])[0][0]

        # Différence absolue composante par composante entre les deux embeddings
        diff = np.abs(emb_cv - emb_job)
        # Produit élément par élément des deux embeddings
        prod = emb_cv * emb_job

        # Concaténation : CV + Offre + Similarité ceci sera donné au modèle ML 
        features = np.concatenate([np.array([similarity]), diff, prod])

        return features
