import chromadb
from chromadb.utils import embedding_functions
import os

CHROMA_DB_PATH = "data/vector_db"

def get_chroma_client():
    """Initialise le client ChromaDB persistant."""
    if not os.path.exists(CHROMA_DB_PATH):
        os.makedirs(CHROMA_DB_PATH)
    return chromadb.PersistentClient(path=CHROMA_DB_PATH)

def get_collection():
    """Récupère ou crée la collection d'innovations."""
    client = get_chroma_client()
    # Configuration d'une fonction d'embedding locale et rapide (all-MiniLM-L6-v2 par défaut)
    default_ef = embedding_functions.DefaultEmbeddingFunction()
    
    return client.get_or_create_collection(
        name="innovations_collection",
        embedding_function=default_ef
    )

def add_signal_to_vector_db(signal_id, title, summary, metadata):
    """Ajoute un signal scrapper à la base vectorielle pour recherche sémantique."""
    collection = get_collection()
    
    # On combine le titre et le résumé pour créer le contenu sémantique
    content = f"TITRE: {title}\nDESCRIPTION: {summary}"
    
    collection.add(
        documents=[content],
        metadatas=[metadata],
        ids=[str(signal_id)]
    )

def search_semantic_signals(query, limit=5):
    """Effectue une recherche sémantique (RAG) sur les signaux disponibles."""
    collection = get_collection()
    
    results = collection.query(
        query_texts=[query],
        n_results=limit
    )
    
    # Formater les résultats pour le bot
    formatted_results = []
    if results['documents']:
        for doc, meta in zip(results['documents'][0], results['metadatas'][0]):
            formatted_results.append({
                "source": meta.get("source", "Inconnu"),
                "title": meta.get("title", "Pas de titre"),
                "summary": doc # C'est le contenu indexé
            })
            
    return formatted_results

def format_semantic_results_for_prompt(results):
    """Formate les résultats sémantiques pour le prompt de Gemma."""
    if not results:
        return "Aucun signal sémantiquement proche trouvé."
    
    formatted = "--- SIGNAUX SÉMANTIQUEMENT PERTINENTS (RAG) ---\n"
    for r in results:
        formatted += f"[{r['source']}] {r['title']}\nContexte: {r['summary'][:300]}...\n\n"
    return formatted
