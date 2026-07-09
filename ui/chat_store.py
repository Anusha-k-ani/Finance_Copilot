import json
from pathlib import Path
import uuid

CHAT_FILE = Path("chat_history.json")


def load_chats():
    if CHAT_FILE.exists():
        with open(CHAT_FILE, "r") as f:
            return json.load(f)
    return {}


def save_chats(chats):
    with open(CHAT_FILE, "w") as f:
        json.dump(chats, f, indent=2)


def create_chat():
    chats = load_chats()

    chat_id = str(uuid.uuid4())[:8]

    chats[chat_id] = {
        "title": "New Chat",
        "messages": []
    }

    save_chats(chats)

    return chat_id


def delete_chat(chat_id):
    chats = load_chats()

    if chat_id in chats:
        del chats[chat_id]

    save_chats(chats)