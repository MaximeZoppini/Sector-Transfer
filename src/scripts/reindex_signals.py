import sqlite3
from src.engine.signals import DB_NAME
from src.engine.vector_db import add_signal_to_vector_db

def reindex_all():
    """Récupère tous les signaux SQLite et les injecte dans ChromaDB."""
    print("🚀 Début de la ré-indexation des signaux dans ChromaDB...")
    
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT id, source, title, summary, link, sector FROM weak_signals")
    rows = c.fetchall()
    
    count = 0
    for row in rows:
        signal_id, source, title, summary, link, sector = row
        metadata = {"source": source, "title": title, "sector": sector, "link": link}
        
        try:
            add_signal_to_vector_db(signal_id, title, summary, metadata)
            count += 1
            if count % 50 == 0:
                print(f" -> {count} signaux indexés...")
        except Exception as e:
            print(f" [!] Erreur sur l'id {signal_id}: {e}")
            
    conn.close()
    print(f"✅ Terminé ! {count} signaux sont maintenant disponibles pour la recherche sémantique.")

if __name__ == "__main__":
    reindex_all()
