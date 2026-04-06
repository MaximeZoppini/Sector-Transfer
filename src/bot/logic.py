import discord
from discord.ext import tasks
import asyncio
import os
import re
import time
from datetime import datetime
from src.engine.llm import ask_gemma_streaming, ask_gemma_invent_streaming
from src.engine.database import save_analysis, init_db
from src.engine.knowledge import format_knowledge_for_prompt, get_random_sector, format_invention_context
from src.engine.signals import init_signals_db, get_random_signal
from src.engine.vector_db import search_semantic_signals, format_semantic_results_for_prompt

def log(msg):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] [SECTOR-BOT] {msg}")

class SectorBot(discord.Client):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.analysis_queue = asyncio.Queue()

    async def setup_hook(self):
        # Initialisation des DB locales
        init_db()
        init_signals_db()
        # Lancement du travailleur asynchrone
        self.worker.start()

    async def on_ready(self):
        log(f"Connecté en tant que {self.user} | Mode : Prêt pour analyse")

    # --- TRAVAILLEUR (QUEUE WORKER) ---
    @tasks.loop(seconds=1)
    async def worker(self):
        if self.analysis_queue.empty(): return

        topic, user_msg = await self.analysis_queue.get()
        log(f"🔬 Analyse stratégique lancée : {topic}")
        
        status_msg = await user_msg.channel.send(f"🛰️ **Récupération des données pour : {topic}...**")
        
        try:
            # 1. DATA COLLECTION (SIGNAL RETRIEVAL)
            await status_msg.edit(content=f"🔍 **[1/2] Analyse des signaux faibles pour : {topic}...**")
            
            # Recherche sémantique (RAG) dans les signaux scrapés
            semantic_results = search_semantic_signals(topic, limit=5)
            data_context = format_semantic_results_for_prompt(semantic_results)
            
            # Récupération automatique des analogies (échecs et succès)
            formatted_knowledge = format_knowledge_for_prompt(topic)

            # 2. IA REASONING (Gemma via Ollama)
            thread = await status_msg.create_thread(name=f"Analyse-{topic}", auto_archive_duration=1440)
            thinking_msg = await thread.send("⚙️ *Gemma commence le raisonnement par analogie...*")
            await status_msg.edit(content=f"🧠 **[2/2] Génération du rapport de transportabilité...**")
            
            full_response = await ask_gemma_streaming(topic, data_context, formatted_knowledge, thinking_msg, log)
            
            try: await thinking_msg.delete()
            except: pass

            # 3. EXTRACTION DES SCORES (Parsing)
            score_match = re.search(r'\[SCORE_FAISABILITE\]\s*:\s*(.+)', full_response, re.IGNORECASE)
            verdict_match = re.search(r'\[VERDICT_TIMING\]\s*:\s*(.+)', full_response, re.IGNORECASE)
            
            score = score_match.group(1).strip() if score_match else "N/A"
            verdict = verdict_match.group(1).strip() if verdict_match else "Inconnu"
            
            # Nettoyage du rapport (on enlève les balises de score pour le texte brut)
            clean_details = re.sub(r'\[SCORE_FAISABILITE\].*?\n|\[VERDICT_TIMING\].*?\n', '', full_response, flags=re.IGNORECASE).strip()
            if not clean_details: clean_details = full_response

            # 4. ARCHIVAGE
            await asyncio.to_thread(save_analysis, topic, score, verdict, clean_details, data_context)

            # 5. RESTITUTION FINALE
            await status_msg.edit(content=f"✅ **Analyse de {topic} terminée**\n🎯 **Score :** {score} | ⏳ **Timing :** {verdict}")
            await thread.send(f"🚀 **RAPPORT SECTOR-TRANSFER : {topic}**")
            
            # Envoi par morceaux pour respecter la limite de 2000 caractères Discord
            for i in range(0, len(clean_details), 1900):
                await thread.send(clean_details[i:i+1900])
            
            log(f"[{topic}] Analyse terminée et archivée.")

        except Exception as e:
            log(f"ERREUR GLOBALE : {e}")
            await status_msg.edit(content=f"⚠️ **Erreur sur {topic}** : L'IA a rencontré un problème (Base locale saturée ou Ollama éteint).")
        finally:
            self.analysis_queue.task_done()

    async def handle_invention(self, message):
        """Orchestre la génération d'une invention par analogie."""
        status_msg = await message.channel.send("🧪 **Recherche d'un signal faible pour l'idéation...**")
        
        # 1. Puiser un signal au hasard
        signal = get_random_signal()
        if not signal:
            await status_msg.edit(content="⚠️ Base de signaux vide. Lancez le scraper d'abord !")
            return
            
        # 2. Choisir un secteur cible au hasard
        target_sector = get_random_sector()
        
        await status_msg.edit(content=f"🎯 **Signal source** : `{signal[1]}`\n🏗️ **Marché cible** : `{target_sector}`\n🧠 Gemma commence l'invention...")
        
        # 3. Préparer le contexte et lancer Gemma
        context = format_invention_context(signal, signal[1])
        
        thread = await status_msg.create_thread(name=f"Invention-{signal[1][:20]}", auto_archive_duration=1440)
        full_response = await ask_gemma_invent_streaming(signal, target_sector, context, thread, log)
        
        await status_msg.edit(content=f"✅ **Invention terminée !**\nLa proposition pour `{target_sector}` est disponible dans le fil dédié.")
        
        # Envoi par morceaux
        for i in range(0, len(full_response), 1900):
            await thread.send(full_response[i:i+1900])
        
        log(f"🧪 Invention générée pour {target_sector} à partir de {signal[1]}")

    # --- COMMANDES ---
    async def on_message(self, message):
        if message.author == self.user or not message.content.startswith('!sector'): return
        
        args = message.content.split(' ', 1)
        if args[1].lower() == "help":
            embed = discord.Embed(title="🚀 Sector-Transfer - Aide", color=0x00FF00)
            embed.add_field(name="🔍 Analyse", value="`!sector [SUJET]` (ex: !sector IA en santé)", inline=False)
            embed.add_field(name="🧪 Invention", value="`!sector invent` (Génère une idée par analogie)", inline=False)
            embed.set_footer(text="Gemma 27B local engine activated.")
            await message.channel.send(embed=embed)
            return

        if args[1].lower() == "invent":
            await self.handle_invention(message)
            return

        topic = args[1]
        pos = self.analysis_queue.qsize() + 1
        await message.channel.send(f"📥 **{topic}** ajouté à la file (Position {pos}).", delete_after=5)
        await self.analysis_queue.put((topic, message))
