import json
import os

DATA_FILE = "data/players.json"

def load_players():
    """
    Charge les données des joueurs depuis le fichier JSON.
    Retourne un dictionnaire vide si le fichier n'existe pas.
    """
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def save_players(players):
    """
    Sauvegarde les données des joueurs dans le fichier JSON.
    """
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(players, f, indent=4, ensure_ascii=False)
