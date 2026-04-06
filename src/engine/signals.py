import sqlite3
import os
import re
from datetime import datetime
from src.engine.vector_db import add_signal_to_vector_db

DB_NAME = "data/sector_transfer.db"
VAULT_SIGNALS_DIR = "vault/signals"

def create_obsidian_signal_note(source, title, link, summary, sector):
    """Crée une note Markdown pour un signal faible dans le Vault Obsidian."""
    if not os.path.exists(VAULT_SIGNALS_DIR):
        os.makedirs(VAULT_SIGNALS_DIR)
        
    # Nettoyage du titre pour le nom de fichier (max 50 chars)
    safe_title = re.sub(r'[^\w\s]', '', title)[:50].strip()
    filename = f"{datetime.now().strftime('%Y-%m-%d')}_{safe_title}.md"
    file_path = os.path.join(VAULT_SIGNALS_DIR, filename)
    
    content = f"""---
source: "{source}"
sector: "{sector}"
date: "{datetime.now().strftime('%Y-%m-%d')}"
---
# {title}
**Base** : [[{source}]] | **Secteur** : [[{sector}]]

## 🛰️ Détails du Signal
{summary}

## 🔗 Lien Original
[Lire l'article]({link})

---
#signal #sourcing #innovation
"""
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content.strip())

def init_signals_db():
    """Initialise la table des signaux faibles (Weak Signals) collectés."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS weak_signals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT,
                    title TEXT,
                    link TEXT,
                    summary TEXT,
                    published DATETIME,
                    sector TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )''')
    conn.commit()
    conn.close()

def save_signal(source, title, link, summary, published, sector="Général"):
    """Enregistre un signal faible détecté et l'indexe dans ChromaDB."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Vérification pour éviter les doublons par lien
    c.execute("SELECT id FROM weak_signals WHERE link = ?", (link,))
    existing = c.fetchone()
    if existing is None:
        c.execute("INSERT INTO weak_signals (source, title, link, summary, published, sector) VALUES (?, ?, ?, ?, ?, ?)", 
                  (source, title, link, summary, published, sector))
        conn.commit()
        last_id = c.lastrowid
        
        # Indexation dans ChromaDB pour la recherche sémantique (RAG)
        metadata = {"source": source, "title": title, "sector": sector, "link": link}
        add_signal_to_vector_db(last_id, title, summary, metadata)
        
        # Ajout d'une fiche Markdown dans le Vault Obsidian (pour visuel perso)
        create_obsidian_signal_note(source, title, link, summary, sector)
    conn.close()

def get_latest_signals(limit=10, sector=None):
    """Récupère les derniers signaux pour enrichir le contexte de l'IA."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    if sector:
        c.execute("SELECT source, title, summary FROM weak_signals WHERE sector = ? ORDER BY published DESC LIMIT ?", (sector, limit))
    else:
        c.execute("SELECT source, title, summary FROM weak_signals ORDER BY published DESC LIMIT ?", (limit,))
    results = c.fetchall()
    conn.close()
    return results

def format_signals_for_prompt(signals):
    """Formate les signaux bruts en texte lisible pour le prompt."""
    if not signals:
        return "Aucun signal récent détecté."
    
    formatted = "--- SIGNAUX RÉCENTS DÉTECTÉS ---\n"
def get_random_signal():
    """Récupère un signal aléatoire pour le moteur d'invention."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT source, title, summary, link, sector FROM weak_signals ORDER BY RANDOM() LIMIT 1")
    result = c.fetchone()
    conn.close()
    return result
