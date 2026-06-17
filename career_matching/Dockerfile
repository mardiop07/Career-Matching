FROM python:3.10-slim

# Dossier de travail dans le container
WORKDIR /app

# Installer les dépendances du projet
COPY requirements.txt /app/requirements.txt
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r /app/requirements.txt

# Copier uniquement le front Streamlit
COPY career_matching /app/career_matching

# Port utilisé par Streamlit
EXPOSE 8501

# Lancer l'application Streamlit
CMD ["streamlit", "run", "career_matching/app.py", "--server.address=0.0.0.0", "--server.port=8501"]
