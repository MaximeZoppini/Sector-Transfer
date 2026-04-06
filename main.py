import os
import sys
import asyncio
import discord
from dotenv import load_dotenv
from src.bot.logic import SectorBot, log

# Charger les secrets
load_dotenv()
TOKEN = os.getenv('DISCORD_TOKEN')

if not TOKEN:
    log("[ERREUR CRITIQUE] DISCORD_TOKEN introuvable dans le fichier .env !")
    sys.exit(1)

def run():
    """Point d'entrée principal de l'application Sector-Transfer."""
    intents = discord.Intents.default()
    intents.message_content = True
    
    client = SectorBot(intents=intents)

    try:
        log("Initialisation du système Sector-Transfer...")
        asyncio.run(client.start(TOKEN))
    except KeyboardInterrupt:
        log("Fermeture du système demandée par l'utilisateur.")
        sys.exit(0)
    except Exception as e:
        log(f"Crash inattendu : {e}")
        sys.exit(1)

if __name__ == "__main__":
    run()
