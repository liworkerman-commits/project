"""Simple file management helpers."""
from __future__ import annotations

from pathlib import Path
from typing import List


def list_directory(path: str) -> List[str]:
    target = Path(path).expanduser().resolve()
    if not target.exists() or not target.is_dir():
        raise FileNotFoundError(f"Directory not found: {target}")
    return sorted(item.name for item in target.iterdir())


def read_file(path: str, *, max_chars: int = 4000) -> str:
    target = Path(path).expanduser().resolve()
    if not target.exists() or not target.is_file():
        raise FileNotFoundError(f"File not found: {target}")
    content = target.read_text(encoding="utf-8")
    if len(content) > max_chars:
        return content[:max_chars] + "\n... (truncated)"
    return content


def write_file(path: str, content: str) -> str:
    target = Path(path).expanduser().resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"Wrote {len(content)} characters to {target}"


__all__ = ["list_directory", "read_file", "write_file"]
