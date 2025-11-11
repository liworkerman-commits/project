from __future__ import annotations
import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Optional

_STORAGE_PATH = Path.home() / ".personal_ai_assistant" / "reminders.json"

@dataclass
class Reminder:
    text: str
    due_at: Optional[str] = None  # ISO-8601
    tz: Optional[str] = None

def _load() -> List[Reminder]:
    if not _STORAGE_PATH.exists():
        return []
    try:
        data = json.loads(_STORAGE_PATH.read_text(encoding="utf-8"))
        return [Reminder(**item) for item in data]
    except Exception:
        return []

def _save(items: List[Reminder]) -> None:
    _STORAGE_PATH.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps([asdict(i) for i in items], ensure_ascii=False, indent=2)
    _STORAGE_PATH.write_text(payload, encoding="utf-8")
    try:
        _STORAGE_PATH.chmod(0o600)
    except Exception:
        pass

def add(text: str, due_at: Optional[str] = None, tz: Optional[str] = None) -> str:
    items = _load()
    items.append(Reminder(text=text, due_at=due_at, tz=tz))
    _save(items)
    return f"Reminder added: {text}"

def list_all() -> List[Reminder]:
    return _load()
