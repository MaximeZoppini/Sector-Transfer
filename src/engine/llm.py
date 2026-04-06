import os
import json
import requests
import asyncio
import time
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL = os.getenv('OLLAMA_URL', "http://localhost:11434/api/generate")
# Nom du modèle configuré via Modelfile (le nom que vous donnerez lors du ollama create)
MODEL_NAME = os.getenv('MODEL_NAME', "sector-transfer-ai")
TIMEOUT_OLLAMA = 600

def build_analysis_prompt(topic, data_context, vault_knowledge=""):
    """Construit le prompt pour l'analyse stratégique d'une innovation."""
    return (
        f"Tu es l'agent IA de Sector-Transfer, expert en intelligence stratégique et analyse granulaire.\n"
        f"ANALYSE DU SUJET : {topic}\n\n"
        f"--- CONTEXTE ET SIGNAUX FAIBLES (TEMPS RÉEL) ---\n{data_context}\n\n"
        f"--- BASE DE CONNAISSANCES & MATURITÉ (VAULT OBSIDIAN) ---\n{vault_knowledge}\n\n"
        f"INSTRUCTIONS STRICTES :\n"
        f"1. Analyse le [SCORE_FAISABILITE] (0-100) en comparant la maturité du secteur cible (via le Baromètre) et l'historique des solutions similaires.\n"
        f"2. Utilise le [VERDICT_TIMING]: Mature, Trop Tôt, ou Post-Mature.\n"
        f"3. Structure ton rapport selon les 3 piliers : Analogie Granulaire (quelle solution précise ?), Score de Maturité (pourquoi maintenant ?) et Gestion du Risque (quels post-mortems éviter ?)."
    )

async def ask_gemma_streaming(topic, data_context, vault_knowledge, discord_msg, log_func):
    """Interroge Ollama en streaming et met à jour Discord en temps réel."""
    prompt = build_analysis_prompt(topic, data_context, vault_knowledge)
    payload = {"model": MODEL_NAME, "prompt": prompt, "stream": True}
    
    full_response = ""
    last_discord_update = time.time()
    
    def run_request():
        return requests.post(OLLAMA_URL, json=payload, stream=True, timeout=TIMEOUT_OLLAMA)

    response = await asyncio.to_thread(run_request)
    
    if response.status_code != 200:
        err_msg = f"Erreur API Ollama ({response.status_code}): {response.text}"
        log_func(err_msg)
        raise Exception(f"Backend Ollama indisponible (Code {response.status_code})")

    for line in response.iter_lines():
        if line:
            try:
                chunk = json.loads(line)
                content = chunk.get("response", "")
                full_response += content
                
                # Mise à jour Discord toutes les 2.5 secondes pour éviter le rate limit
                if time.time() - last_discord_update > 2.5:
                    preview = full_response[-1500:]
                    try: 
                        await discord_msg.edit(content=f"🧠 **Réflexion stratégique en cours...**\n```markdown\n...{preview}█\n```")
                    except: 
                        pass
                    last_discord_update = time.time()

                if chunk.get("done"): break
            except json.JSONDecodeError:
                pass
                
def build_invention_prompt(signal, target_sector, context):
    """Construit le prompt pour le moteur d'invention par analogie."""
    return (
        f"Tu es l'agent IA de Sector-Transfer, expert en 'Analogical Ideation' et invention stratégique.\n"
        f"SIGNAL SOURCE : {signal[1]} (Secteur: {signal[4]})\n"
        f"SECTEUR CIBLE : {target_sector}\n\n"
        f"--- CONTEXTE GLOBAL (MATURITÉ & ANALOGIES) ---\n{context}\n\n"
        f"TA MISSION :\n"
        f"1. **Inventer** une application concrète de cette technologie ({signal[1]}) pour le secteur {target_sector}.\n"
        f"2. Évaluer la **Difficulté Technique** (1-10) et le **Risque de Timing**.\n"
        f"3. Proposer un nom de projet temporaire.\n"
        f"Structure ton rapport avec : [NOM_PROJET], [SYNOPISIS], [ANALOGIE], [DÉFI_MOTEUR] et [SCORE_POTENTIEL]."
    )

async def ask_gemma_invent_streaming(signal, target_sector, context, discord_msg, log_func):
    """Lance le moteur d'invention en streaming."""
    prompt = build_invention_prompt(signal, target_sector, context)
    payload = {"model": MODEL_NAME, "prompt": prompt, "stream": True}
    
    full_response = ""
    last_discord_update = time.time()
    
    response = await asyncio.to_thread(lambda: requests.post(OLLAMA_URL, json=payload, stream=True, timeout=TIMEOUT_OLLAMA))
    
    for line in response.iter_lines():
        if line:
            try:
                chunk = json.loads(line)
                content = chunk.get("response", "")
                full_response += content
                if time.time() - last_discord_update > 2.5:
                    try: await discord_msg.edit(content=f"🧪 **Invention en cours d'idéation...**\n```\n...{full_response[-1500:]}█\n```")
                    except: pass
                    last_discord_update = time.time()
                if chunk.get("done"): break
            except json.JSONDecodeError: pass
    return full_response
