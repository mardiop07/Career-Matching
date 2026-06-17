import sqlite3
import pandas as pd
import os
from datetime import datetime

# Chemin absolu pour éviter les erreurs de "fichier introuvable"
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, 'data', 'feedback.db')
ARTIFACTS_PATH = os.path.join(BASE_DIR, 'artifacts')

def init_feedback_db():
    """Initialise la base de données SQLite pour les feedbacks."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    # On stocke aussi les vecteurs (ou les textes) pour pouvoir ré-entraîner
    c.execute('''CREATE TABLE IF NOT EXISTS feedbacks
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  cv_id TEXT, 
                  job_id TEXT,
                  predicted_score REAL, 
                  actual_outcome INTEGER, 
                  timestamp DATETIME)''')
    conn.commit()
    conn.close()
    print(f"✅ BDD Feedback initialisée : {DB_PATH}")

def save_feedback(data: dict):
    """Sauvegarde un feedback et retourne le nombre total de nouveaux feedbacks."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO feedbacks (cv_id, job_id, predicted_score, actual_outcome, timestamp)
        VALUES (?, ?, ?, ?, ?)
    """, (data['cv_id'], data['job_id'], data['score'], data['outcome'], datetime.now()))
    
    conn.commit()
    
    # Compter combien de données on a
    c.execute("SELECT COUNT(*) FROM feedbacks")
    count = c.fetchone()[0]
    conn.close()
    
    return count

def load_feedback_data():
    """Récupère les données de feedback sous forme de DataFrame Pandas."""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM feedbacks", conn)
    conn.close()
    return df