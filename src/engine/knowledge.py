def get_random_sector():
    """Récupère un secteur cible aléatoire parmi ceux connus."""
    sectors = ["Santé (MedTech)", "Logistique & Transport", "Énergie (Cleantech)", "Grand Public (Consumer)", "IA & Data Center", "AgriTech"]
    import random
    return random.choice(sectors)

def format_invention_context(signal, topic):
    """Prépare le terrain pour une invention par analogie."""
    barometer = get_market_barometer()
    relevant_solutions = get_relevant_vault_files(topic, subfolders=["solutions"])
    
    formatted = "--- 🛰️ SIGNAL SOURCE (INNOVATION DÉTECTÉE) ---\n"
    formatted += f"Innovation : {signal[1]}\nRésumé : {signal[2]}\nSecteur d'origine : {signal[4]}\n\n"
    
    formatted += "--- 📊 BAROMÈTRE DE MATURITÉ DU MARCHÉ CIBLE ---\n"
    formatted += barometer + "\n\n"
    
    return formatted
    """Charge un fichier texte/markdown en gérant l'absence éventuelle."""
    if not os.path.exists(path):
        return ""
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()

def get_market_barometer():
    """Charge les données globales de maturité du marché."""
    return load_text_file(MATURITY_FILE)

def get_relevant_vault_files(topic_query, subfolders=["solutions", "signals"]):
    """Recherche sémantique simplifiée dans toutes les couches du Vault."""
    relevant_data = []
    query = topic_query.lower()
    
    for sub in subfolders:
        dir_path = os.path.join(VAULT_BASE_DIR, sub)
        if not os.path.exists(dir_path): continue
        
        for filename in os.listdir(dir_path):
            if filename.endswith(".md"):
                file_path = os.path.join(dir_path, filename)
                content = load_text_file(file_path)
                
                # Vérification de pertinence granulaire
                if query in content.lower() or query in filename.lower():
                    relevant_data.append({
                        "id": filename.replace(".md", ""),
                        "category": sub,
                        "content": content
                    })
    
    # On limite à 5 résultats les plus pertinents par défaut
    return relevant_data[:5]

def format_knowledge_for_prompt(topic):
    """
    Formate les connaissances "Maturité", "Solutions passées" et "Signaux récents" 
    pour le prompt de Gemma.
    """
    barometer = get_market_barometer()
    relevant_files = get_relevant_vault_files(topic)
    
    formatted = "--- 📊 BAROMÈTRE DE MATURITÉ DU MARCHÉ ---\n"
    formatted += barometer + "\n\n"
    
    formatted += "--- 🧭 ANALOGIES DE SOLUTIONS SPÉCIFIQUE (VAULT) ---\n"
    if not relevant_files:
        formatted += "Aucune solution historique similaire directe trouvée.\n"
    else:
        for item in relevant_files:
            # On ignore le frontmatter YAML
            clean_content = re.sub(r'---.*?---', '', item['content'], flags=re.DOTALL).strip()
            # On ajoute un titre clair sur la catégorie de connaissance
            prefix = "[HISTORIQUE]" if item['category'] == "solutions" else "[SIGNAL RÉCENT]"
            formatted += f"### {prefix} {item['id']}\n{clean_content[:800]}\n\n"
            
    return formatted
