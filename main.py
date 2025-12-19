import discord
from discord.ext import commands
from dotenv import load_dotenv
import os
import asyncio

# Charge le token depuis le fichier .env
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise RuntimeError(
        "DISCORD_TOKEN non trouvé. Ajoute un fichier .env avec DISCORD_TOKEN=ton_token ou définis la variable d'environnement."
    )

# Intents du bot
intents = discord.Intents.default()
# Active la lecture du contenu des messages pour permettre de répondre via des replies
intents.message_content = True

# Création du bot
bot = commands.Bot(command_prefix="!", intents=intents)

# Événement ready
@bot.event
async def on_ready():
    print(f"✅ Bot connecté : {bot.user}")
    try:
        # Synchronisation des commandes slash
        synced = await bot.tree.sync()
        print(f"🔄 {len(synced)} commandes synchronisées")
    except Exception as e:
        print(f"Erreur lors de la synchronisation : {e}")

# Lancement du bot avec cogs/game.py
async def main():
    async with bot:
        # Chargement du cog game
        await bot.load_extension("cogs.game")
        # Démarrage du bot
        await bot.start(TOKEN)

# Exécution
if __name__ == "__main__":
    asyncio.run(main())
