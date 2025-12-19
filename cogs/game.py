import discord
from discord.ext import commands
from discord import app_commands
import random
import os
import asyncio
from datetime import datetime
from models.player import Player
from utils import load_players, save_players

ASSETS_DIR = "assets"

ENIGMES = [
    {"question": "Je suis un labyrinthe sans murs, qui suis-je ?",
     "answer": "cerveau", "difficulty": 1, "hint": "Je suis dans ta tête 🧠", "image": "cerveau.gif"},
    {"question": "Je peux voler sans ailes, pleurer sans yeux, qui suis-je ?",
     "answer": "nuage", "difficulty": 2, "hint": "Je flotte dans le ciel ☁️", "image": "nuage.gif"},
    {"question": "Je suis toujours devant toi mais tu ne peux jamais m’atteindre, qui suis-je ?",
     "answer": "avenir", "difficulty": 3, "hint": "Je représente le futur ⏳", "image": "avenir.gif"}
]

class Game(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.current_enigmes = {}

    @app_commands.command(name="enigme", description="Recevoir une énigme mythologique")
    async def enigme(self, interaction: discord.Interaction):
        user_id = str(interaction.user.id)
        enigme = random.choice(ENIGMES)
        self.current_enigmes[user_id] = (enigme, datetime.now())

        file_path = os.path.join(ASSETS_DIR, enigme["image"])
        if not os.path.exists(file_path):
            await interaction.response.send_message("❌ Image introuvable.")
            return

        file = discord.File(file_path, filename=enigme["image"])
        embed = discord.Embed(
            title="🧩 Énigme Mythologique",
            description=f"{enigme['question']}\n\n*Utilise `/indice` si tu veux un indice*",
            color=discord.Color.orange()
        )
        embed.set_image(url=f"attachment://{enigme['image']}")
        await interaction.response.send_message(embed=embed, file=file)

        async def timer():
            await asyncio.sleep(30)
            if user_id in self.current_enigmes:
                del self.current_enigmes[user_id]
                await interaction.followup.send("⏱ Temps écoulé !")
        self.bot.loop.create_task(timer())

    @app_commands.command(name="indice", description="Obtenir un indice")
    async def indice(self, interaction: discord.Interaction):
        user_id = str(interaction.user.id)
        if user_id not in self.current_enigmes:
            await interaction.response.send_message("❌ Pas d'énigme active.")
            return
        enigme, _ = self.current_enigmes[user_id]
        await interaction.response.send_message(f"💡 Indice : {enigme['hint']}")

    @app_commands.command(name="reponse", description="Répondre à l'énigme")
    async def reponse(self, interaction: discord.Interaction, reponse: str):
        user_id = str(interaction.user.id)
        players = load_players()

        if user_id not in self.current_enigmes:
            await interaction.response.send_message("❌ Pas d'énigme active.")
            return

        enigme, start_time = self.current_enigmes[user_id]
        correct = enigme["answer"]

        data = players.get(
            user_id,
            {"level": 1, "xp": 0, "badges": [], "history": {"correct": 0, "incorrect": 0}}
        )

        player = Player(user_id, data["level"], data["xp"], data["badges"], data["history"])

        file_path = os.path.join(ASSETS_DIR, enigme["image"])
        if not os.path.exists(file_path):
            await interaction.response.send_message("❌ Image introuvable.")
            return
        file = discord.File(file_path, filename=enigme["image"])

        if reponse.lower() == correct:
            del self.current_enigmes[user_id]
            temps = (datetime.now() - start_time).seconds
            xp = enigme["difficulty"] * 5 + max(0, 10 - temps)
            level_up = player.add_xp(xp)
            player.record_answer(True)

            players[user_id] = {
                "level": player.level,
                "xp": player.xp,
                "badges": player.badges,
                "history": player.history
            }
            save_players(players)

            embed = discord.Embed(
                title="✅ Bonne réponse !",
                description=f"Niveau : {player.level}\nXP : {player.xp}",
                color=discord.Color.green()
            )
            embed.set_image(url=f"attachment://{enigme['image']}")
            if level_up:
                embed.add_field(name="🎉 Level Up", value="Tu as monté de niveau !")
            await interaction.response.send_message(embed=embed, file=file)
        else:
            player.record_answer(False)
            players[user_id] = {
                "level": player.level,
                "xp": player.xp,
                "badges": player.badges,
                "history": player.history
            }
            save_players(players)
            await interaction.response.send_message("❌ Mauvaise réponse.")

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        # Permet aux utilisateurs de répondre à l'énigme en reply au message du bot
        if message.author.bot:
            return
        if not message.reference or not message.reference.message_id:
            return
        try:
            referenced = await message.channel.fetch_message(message.reference.message_id)
        except Exception:
            return
        if referenced.author != self.bot.user:
            return
        if not referenced.embeds:
            return
        embed = referenced.embeds[0]
        if embed.title != "🧩 Énigme Mythologique":
            return

        user_id = str(message.author.id)
        if user_id not in self.current_enigmes:
            await message.reply("❌ Pas d'énigme active.")
            return
        enigme, start_time = self.current_enigmes[user_id]
        correct = enigme["answer"]

        players = load_players()
        data = players.get(
            user_id,
            {"level": 1, "xp": 0, "badges": [], "history": {"correct": 0, "incorrect": 0}}
        )
        player = Player(user_id, data["level"], data["xp"], data["badges"], data["history"])

        file_path = os.path.join(ASSETS_DIR, enigme["image"])
        if not os.path.exists(file_path):
            await message.reply("❌ Image introuvable.")
            return
        file = discord.File(file_path, filename=enigme["image"])

        if message.content.lower().strip() == correct:
            del self.current_enigmes[user_id]
            temps = (datetime.now() - start_time).seconds
            xp = enigme["difficulty"] * 5 + max(0, 10 - temps)
            level_up = player.add_xp(xp)
            player.record_answer(True)

            players[user_id] = {
                "level": player.level,
                "xp": player.xp,
                "badges": player.badges,
                "history": player.history
            }
            save_players(players)

            embed = discord.Embed(
                title="✅ Bonne réponse !",
                description=f"Niveau : {player.level}\nXP : {player.xp}",
                color=discord.Color.green()
            )
            embed.set_image(url=f"attachment://{enigme['image']}")
            if level_up:
                embed.add_field(name="🎉 Level Up", value="Tu as monté de niveau !")
            await message.reply(embed=embed, file=file)
        else:
            player.record_answer(False)
            players[user_id] = {
                "level": player.level,
                "xp": player.xp,
                "badges": player.badges,
                "history": player.history
            }
            save_players(players)
            await message.reply("❌ Mauvaise réponse.")

    @app_commands.command(name="profil", description="Voir ton profil")
    async def profil(self, interaction: discord.Interaction):
        players = load_players()
        user_id = str(interaction.user.id)
        data = players.get(user_id, {"level": 1, "xp": 0, "badges": [], "history": {"correct":0,"incorrect":0}})
        badges = ", ".join(data.get("badges", [])) or "Aucun"
        embed = discord.Embed(
            title=f"📜 Profil de {interaction.user.name}",
            description=(
                f"Niveau : {data['level']}\n"
                f"XP : {data['xp']}\n"
                f"Badges : {badges}\n"
                f"Réponses correctes : {data['history'].get('correct',0)}\n"
                f"Réponses incorrectes : {data['history'].get('incorrect',0)}"
            ),
            color=discord.Color.blue()
        )
        await interaction.response.send_message(embed=embed)

async def setup(bot):
    await bot.add_cog(Game(bot))
