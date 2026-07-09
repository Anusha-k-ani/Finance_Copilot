import json
import uuid
from pathlib import Path

CHAT_FILE = Path("chat_history.json")
BOOT_FILE = Path(".server_boot_id")
LAST_ACTIVE_FILE = Path(".last_active_chat.json")
_PROCESS_BOOT_ID: str | None = None


def get_process_boot_id() -> str:
    global _PROCESS_BOOT_ID
    if _PROCESS_BOOT_ID is None:
        _PROCESS_BOOT_ID = str(uuid.uuid4())
    return _PROCESS_BOOT_ID


def load_chats():
    if CHAT_FILE.exists():
        with open(CHAT_FILE, "r") as file:
            return json.load(file)
    return {}


def save_chats(chats):
    with open(CHAT_FILE, "w") as file:
        json.dump(chats, file, indent=2)


def save_last_active_chat(chat_id: str | None) -> None:
    with open(LAST_ACTIVE_FILE, "w") as file:
        json.dump({"chat_id": chat_id}, file)


def load_last_active_chat() -> str | None:
    if not LAST_ACTIVE_FILE.exists():
        return None

    with open(LAST_ACTIVE_FILE, "r") as file:
        data = json.load(file)

    return data.get("chat_id")


def mark_server_boot(process_boot_id: str) -> bool:
    """Return True when the Streamlit server just restarted."""
    if BOOT_FILE.exists() and BOOT_FILE.read_text().strip() == process_boot_id:
        return False

    BOOT_FILE.write_text(process_boot_id)
    return True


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

    if load_last_active_chat() == chat_id:
        save_last_active_chat(None)