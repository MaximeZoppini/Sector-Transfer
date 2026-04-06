import sqlite3
from datetime import datetime

DB_NAME = "data/sector_transfer.db"

def init_db():
    """Initialise la base de données SQLite pour l'archivage des analyses."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS analyses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic TEXT,
                    score INTEGER,
                    verdict TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    report TEXT,
                    raw_data TEXT
                )''')
    conn.commit()
    conn.close()

def save_analysis(topic, score, verdict, report, raw_data=""):
    """Sauvegarde une analyse complète en base de données."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO analyses (topic, score, verdict, report, raw_data) VALUES (?, ?, ?, ?, ?)", 
              (topic, score, verdict, report, raw_data))
    conn.commit()
    conn.close()
