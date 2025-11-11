"""Tests for ensuring tool responses stay out of provider history."""
from __future__ import annotations

from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from personal_ai_assistant.assistant import PersonalAIAssistant
from personal_ai_assistant.config import AssistantConfig, ProviderConfig


def build_assistant() -> PersonalAIAssistant:
    config = AssistantConfig(
        provider="openrouter",
        openrouter=ProviderConfig(api_key="test", base_url="https://example.com"),
    )
    return PersonalAIAssistant(config)


def test_files_tool_does_not_pollute_provider_history(tmp_path: Path) -> None:
    assistant = build_assistant()
    (tmp_path / "sample.txt").write_text("hello", encoding="utf-8")

    response = assistant.ask(f"/files list {tmp_path}")

    assert "sample.txt" in response
    assert assistant.state.history.messages == []
    assert [message.role for message in assistant.state.tool_transcript] == [
        "user",
        "assistant",
    ]
    assert assistant.state.tool_transcript[0].content.startswith("/files list")
    assert assistant.state.tool_transcript[1].content == response


def test_tool_responses_excluded_from_provider_payload(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    assistant = build_assistant()
    sample = tmp_path / "text.txt"
    sample.write_text("alpha beta gamma", encoding="utf-8")

    assistant.ask(f"/analyze words {sample}")
    assert assistant.state.history.messages == []

    captured_payload: dict[str, object] = {}

    def fake_call(payload: dict[str, object]) -> str:
        captured_payload["payload"] = payload
        return "LLM says hi"

    monkeypatch.setattr(assistant, "_call_provider", fake_call)

    reply = assistant.ask("Hello there")

    assert reply == "LLM says hi"
    assert "payload" in captured_payload
    payload = captured_payload["payload"]
    assert isinstance(payload, dict)
    assert payload.get("messages") == [{"role": "user", "content": "Hello there"}]

