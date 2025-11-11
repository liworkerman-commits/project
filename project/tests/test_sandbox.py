
from personal_ai_assistant.tools.file_manager import _resolve_under_root, write_file, read_file
import os, pytest
from pathlib import Path

def test_sandbox_does_not_escape(tmp_path, monkeypatch):
    root = tmp_path / "ws"
    root.mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv("ASSISTANT_WORKDIR", str(root))
    (root / "a.txt").write_text("hi", encoding="utf-8")
    # in root ok
    assert "hi" in read_file(str(root / "a.txt"))
    # escape should fail
    outsider = tmp_path / "outside.txt"
    outsider.write_text("no", encoding="utf-8")
    with pytest.raises(PermissionError):
        _resolve_under_root(str(outsider))
