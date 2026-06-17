# Projet ML / MLOps — Career Matching

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker)
![n8n](https://img.shields.io/badge/n8n-FF6D00?logo=n8n)
![Sentence-BERT](https://img.shields.io/badge/Sentence--BERT-5A3EE6)
![Ollama](https://img.shields.io/badge/Ollama-000000)


Assistant de carrière hybride basé sur Machine Learning + GenAI.

Le projet compare un CV à des offres d’emploi, calcule un score de compatibilité et, si l’utilisateur donne son consentement, déclenche un agent IA (n8n) pour générer une explication du score et une lettre de motivation personnalisée.

## Démarrage rapide (Docker)

Pré‑requis : Docker + Docker Compose.

```bash
docker compose up --build
```

Accès :
- Interface Streamlit : http://localhost:8501
- API FastAPI : http://localhost:8000 (docs : http://localhost:8000/docs)
- Agent IA n8n : http://localhost:5678

Arrêt : 
```bash
docker compose down
```

## Services

- `serving-api` (FastAPI)
  - Scoring CV ↔ offre
  - Endpoints de feedback / retrain
  - Déclenchement de l’agent n8n via webhook
- `front` (Streamlit)
  - Interface utilisateur de simulation en production
- `n8n` (agent IA)
  - Orchestration GenAI (explication du score, génération de lettre, envoi d’email si activé)
  - Boucle Human-in-the-Loop

## Fonctionnalités

- Matching CV ↔ offre avec score (0–100)
- Similarité sémantique + modèle supervisé
- Explication du score de matching
- Génération automatique de lettre de motivation
- Collecte de feedback utilisateur pour le ré-entraînement

## Pipeline ML (résumé)

- Extraction d’embeddings sémantiques (Sentence-Transformers)
- Feature explicite : similarité cosine CV ↔ offre
- Modèle de classification supervisée (Logistic Regression, extensible)
- Le score correspond à la probabilité prédite par le modèle, exprimée en pourcentage
- Seuil de décision configurable via `artifacts/*_metadata.json`

Le modèle d’embedding est utilisé uniquement comme extracteur de features (pas de fine-tuning).

## Rôle de l’agent IA

L’agent IA n’effectue pas de prédiction.
Il interprète les résultats du modèle ML et orchestre les interactions utilisateur :
- génération d’explications compréhensibles,
- génération de lettres de motivation,
- envoi d’emails,
- collecte de feedback pour le retraining.

## Endpoints clés (FastAPI)

- `POST /api/match`
  - Entrées : CV (PDF) + URL d’offre
  - Sortie : score, similarité, version du modèle
- `POST /api/match-search`
  - Entrées : CV (PDF) + intitulé de poste
  - Sortie : top-k offres scorées
- `POST /feedback`
  - Entrées : retour utilisateur (entretien obtenu / refus)
  - Déclenchement automatique du retraining après seuil

## Configuration

Fichiers :
- `.env` : variables de l’API / Streamlit
- `agent/.env` : variables n8n

Variables importantes :
- `N8N_AGENT_WEBHOOK_URL` : API → agent n8n
- `API_BASE`: Streamlit → API

## Structure du projet

```text
projet-ml/
├── agent/              # n8n + workflow agent IA
├── artifacts/          # modèles et métadonnées
├── data/               # raw / processed
├── reporting/          # monitoring (Evidently)
├── scripts/            # features, training, retrain
├── serving/            # API FastAPI
├── career_matching/    # app Streamlit
├── docker-compose.yml
└── README.md
```

## Notes

- Le scraping d’offres peut être bloqué sur certains sites.
- Le déclenchement n8n est conditionné par le consentement et un score minimal.

## Limites actuelles

- Les CV très graphiques ou au format image (ex. CV Canva, CV scannés) peuvent être partiellement mal interprétés lors de l’extraction du texte.
- Le score de matching dépend fortement de la qualité et de la structure du texte extrait.
- Le modèle est entraîné sur un volume initial limité de données annotées.
- Le scraping d’offres peut être bloqué par certains sites (contenu dynamique, protections anti-bot).
- Le système repose actuellement uniquement sur des données textuelles (pas de multimodalité).

## Améliorations futures

- Intégration d’un module OCR pour mieux traiter les CV au format image ou scanné.
- Enrichissement du dataset avec des profils et métiers plus variés afin d’améliorer la généralisation du modèle.
- Mise en place d’un pipeline multimodal combinant texte et signaux visuels.
- Amélioration continue du modèle grâce aux retours utilisateurs (Human-in-the-Loop).
- Comparaison automatique des modèles lors du ré-entraînement avant déploiement en production.



