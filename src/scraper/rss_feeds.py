import feedparser
import time
from datetime import datetime
from src.engine.signals import save_signal, init_signals_db

# Liste initiale de flux RSS pertinents pour l'intelligence stratégique
RSS_FEEDS = {
    "TechCrunch (Innovation)": "https://techcrunch.com/feed/",
    "ArXiv (AI Research)": "http://export.arxiv.org/rss/cs.AI",
    "VentureBeat (AI News)": "https://venturebeat.com/category/ai/feed/",
    "Product Hunt (Lancements)": "https://www.producthunt.com/feed"
}

def fetch_rss_signals():
    """Récupère les derniers signaux à partir des flux RSS configurés."""
    init_signals_db() # Assurer que la table existe
    total_new = 0
    
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [SCRAPER-RSS] Début de la collecte...")
    
    for source_name, url in RSS_FEEDS.items():
        try:
            print(f" -> Récupération de {source_name}...")
            feed = feedparser.parse(url)
            
            for entry in feed.entries:
                # Extraction des données de l'entrée
                title = entry.get('title', 'N/A')
                link = entry.get('link', 'N/A')
                summary = entry.get('summary', 'Pas de description disponible.')
                published = entry.get('published', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
                
                # Assignation automatique de secteur simple (basé sur la source)
                sector = "AI/Machine Learning" if "AI" in source_name or "ArXiv" in source_name else "Stratégie Tech"
                
                # Sauvegarde si non présent
                if link != 'N/A':
                    save_signal(source_name, title, link, summary, published, sector)
                    total_new += 1
                    
        except Exception as e:
            print(f" [!] Erreur sur {source_name}: {e}")
            
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [SCRAPER-RSS] Finie. {total_new} signaux traités.")
    return total_new

if __name__ == "__main__":
    fetch_rss_signals()
