"""OpenRouter provider implementation."""
from __future__ import annotations

from typing import Iterable, Mapping, MutableMapping

from ..config import ProviderConfig
from ..conversation import Message
from .base import LLMProvider


class OpenRouterProvider(LLMProvider):
    """Adapter for the OpenRouter chat completions API."""

    name = "openrouter"
    default_endpoint = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(self, config: ProviderConfig, **kwargs) -> None:
        super().__init__(**kwargs)
        self.config = config

    def build_payload(self, messages: Iterable[Message]) -> MutableMapping[str, object]:
        return {
            "model": self.config.model or "openrouter/auto",
            "messages": [message.__dict__ for message in messages],
            "temperature": self.temperature,
            "max_tokens": self.max_output_tokens,
        }

    def headers(self) -> Mapping[str, str]:
        headers = {"Authorization": f"Bearer {self.config.api_key}", "Content-Type": "application/json"}
        headers.update(self.config.extra_headers)
        return headers

    def endpoint(self) -> str:
        return self.config.base_url or self.default_endpoint

    def parse_response(self, response_json: Mapping[str, object]) -> str:
        choices = response_json.get("choices")
        if not choices:
            raise ValueError("OpenRouter response missing 'choices'")
        message = choices[0].get("message")
        if not isinstance(message, Mapping):
            raise ValueError("OpenRouter response missing message content")
        content = message.get("content")
        if not isinstance(content, str):
            raise ValueError("OpenRouter response content missing or not a string")
        return content


__all__ = ["OpenRouterProvider"]
