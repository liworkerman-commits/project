"""Gemini provider implementation."""
from __future__ import annotations

from typing import Iterable, Mapping, MutableMapping

from ..config import ProviderConfig
from ..conversation import Message
from .base import LLMProvider


class GeminiProvider(LLMProvider):
    """Adapter for the Google Gemini API."""

    name = "gemini"
    default_model = "gemini-1.5-pro"
    default_endpoint_template = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    def __init__(self, config: ProviderConfig, **kwargs) -> None:
        super().__init__(**kwargs)
        self.config = config

    def build_payload(self, messages: Iterable[Message]) -> MutableMapping[str, object]:
        contents = []
        for message in messages:
            if message.role == "system":
                contents.append({"role": "user", "parts": [{"text": f"System instruction: {message.content}"}]})
            else:
                contents.append({"role": message.role, "parts": [{"text": message.content}]})
        return {
            "contents": contents,
            "generationConfig": {
                "temperature": self.temperature,
                "maxOutputTokens": self.max_output_tokens,
            },
        }

    def headers(self) -> Mapping[str, str]:
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.config.api_key,
        }
        headers.update(self.config.extra_headers)
        return headers

    def endpoint(self) -> str:
        model = self.config.model or self.default_model
        if self.config.base_url:
            return self.config.base_url
        return self.default_endpoint_template.format(model=model)

    def parse_response(self, response_json: Mapping[str, object]) -> str:
        candidates = response_json.get("candidates")
        if not candidates:
            raise ValueError("Gemini response missing candidates")
        content = candidates[0].get("content")
        if not isinstance(content, Mapping):
            raise ValueError("Gemini response missing content")
        parts = content.get("parts")
        if not isinstance(parts, list) or not parts:
            raise ValueError("Gemini response parts missing")
        text = parts[0].get("text")
        if not isinstance(text, str):
            raise ValueError("Gemini response text missing")
        return text


__all__ = ["GeminiProvider"]
