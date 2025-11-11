from __future__ import annotations
import os
from pathlib import Path

_ROOT = Path(os.getenv("ASSISTANT_WORKDIR", os.getcwd())).resolve()
_MAX_READ_BYTES = 10 * 1024 * 1024  # 10 MB

def _resolve_under_root(path: str) -> Path:
    target = Path(path).expanduser().resolve()
    try:
        target.relative_to(_ROOT)
    except ValueError:
        raise PermissionError(f"Access outside of sandbox root is forbidden: {target} (root={_ROOT})")
    return target

def read_file(path: str, max_chars: int = 200_000) -> str:
    target = _resolve_under_root(path)
    if not target.exists():
        raise FileNotFoundError(f"File not found: {target}")
    if target.is_dir():
        raise IsADirectoryError(f"Path is a directory: {target}")
    if target.stat().st_size > _MAX_READ_BYTES:
        raise ValueError(f"File too large (> {_MAX_READ_BYTES} bytes): {target.name}")
    content = target.read_text(encoding="utf-8", errors="replace")
    if len(content) > max_chars:
        return content[:max_chars] + "\n... (truncated)"
    return content

def write_file(path: str, content: str) -> str:
    target = _resolve_under_root(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    try:
        target.chmod(0o600)
    except Exception:
        pass
    return f"Wrote {len(content)} characters to {target}"
