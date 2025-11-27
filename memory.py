# backend/memory.py
from pathlib import Path
import json
from datetime import datetime

MEMORY_FILE = Path("memory_store.jsonl")


def save_interaction(user: str, assistant: str):
    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "ts": datetime.now().isoformat(),
        "user": user,
        "assistant": assistant,
    }
    with MEMORY_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def load_recent(n: int = 10):
    if not MEMORY_FILE.exists():
        return []
    lines = MEMORY_FILE.read_text(encoding="utf-8").splitlines()
    last = lines[-n:]
    return [json.loads(x) for x in last]
