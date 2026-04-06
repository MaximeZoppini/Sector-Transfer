import json
import os

FAILS_JSON = "data/post_mortems/historical_fails.json"
SUCCESS_JSON = "data/post_mortems/historical_success.json"
OUTPUT_DIR = "vault/post_mortems"

def create_markdown(data, is_success=False):
    """Crée un fichier Markdown façon Obsidian pour une innovation."""
    name = data['name']
    year = data['year']
    sector = data['sector']
    # Nettoyage du nom pour le nom de fichier
    safe_name = "".join([c for c in name if c.isalnum() or c in (' ', '-', '_')]).strip()
    file_path = os.path.join(OUTPUT_DIR, f"{safe_name}.md")
    
    tags = data.get('analogy_points', [])
    tags_str = ", ".join([f"[[{t}]]" for t in tags]) # Liens Obsidian
    
    status = "[[Succès]]" if is_success else "[[Échec]]"
    details = data.get('success_factors') if is_success else data.get('post_mortem')
    
    content = f"""---
name: "{name}"
year: {year}
sector: "{sector}"
status: "{'Success' if is_success else 'Failure'}"
---
# {name} ({year})
**Secteur** : [[{sector}]] | **Statut** : {status}

## 🔍 Analyse de Transportabilité
- **Timing** : {details.get('timing')}
- **Maturité** : {details.get('maturity')}
- **Points d'Analogie** : {tags_str}

## 🛡️ Gestion du Risque / Avantage
> {details.get('risk') if not is_success else details.get('advantage')}

---
#sector-transfer #analogy #case-study
"""
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content.strip())
    print(f" -> Créé : {file_path}")

def migrate():
    if not os.path.exists(OUTPUT_DIR): os.makedirs(OUTPUT_DIR)
    
    print("🚀 Migration des données JSON vers le Vault Obsidian...")
    
    if os.path.exists(FAILS_JSON):
        with open(FAILS_JSON, 'r') as f:
            for item in json.load(f): create_markdown(item, is_success=False)
            
    if os.path.exists(SUCCESS_JSON):
        with open(SUCCESS_JSON, 'r') as f:
            for item in json.load(f): create_markdown(item, is_success=True)
            
    print("✅ Migration terminée !")

if __name__ == "__main__":
    migrate()
