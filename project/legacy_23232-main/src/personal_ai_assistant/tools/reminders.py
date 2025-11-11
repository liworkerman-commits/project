"""Reminder storage utilities."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List

_STORAGE_PATH = Path.home() / ".personal_ai_assistant" / "reminders.json"


@dataclass
class Reminder:
    message: str
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat(timespec="seconds") + "Z")


def _load() -> List[Reminder]:
    if not _STORAGE_PATH.exists():
        return []
    data = json.loads(_STORAGE_PATH.read_text(encoding="utf-8"))
    return [Reminder(**item) for item in data]


def _save(reminders: List[Reminder]) -> None:
    _STORAGE_PATH.parent.mkdir(parents=True, exist_ok=True)
    _STORAGE_PATH.write_text(json.dumps([reminder.__dict__ for reminder in reminders], indent=2), encoding="utf-8")


def add_reminder(message: str) -> Reminder:
    reminders = _load()
    reminder = Reminder(message=message)
    reminders.append(reminder)
    _save(reminders)
    return reminder


def list_reminders() -> List[Reminder]:
    return _load()


def clear_reminders() -> None:
    _save([])


__all__ = ["Reminder", "add_reminder", "list_reminders", "clear_reminders"]
