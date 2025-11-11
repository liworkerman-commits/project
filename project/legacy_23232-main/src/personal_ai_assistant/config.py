"""Configuration helpers for the personalized AI assistant."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Dict, Optional


@dataclass
class ProviderConfig:
    """Configuration for a single LLM provider."""

    api_key: str
    model: Optional[str] = None
    extra_headers: Dict[str, str] = field(default_factory=dict)
    base_url: Optional[str] = None


@dataclass
class AssistantConfig:
    """Top level configuration for the assistant."""

    provider: str
    openrouter: Optional[ProviderConfig] = None
    gemini: Optional[ProviderConfig] = None
    chatgpt: Optional[ProviderConfig] = None
    temperature: float = 0.2
    max_output_tokens: int = 2048

    @classmethod
    def from_env(cls) -> "AssistantConfig":
        """Build a configuration object from environment variables."""

        provider = os.getenv("ASSISTANT_PROVIDER", "openrouter").lower()

        def build_provider(prefix: str, default_model: Optional[str] = None) -> Optional[ProviderConfig]:
            api_key = os.getenv(f"{prefix}_API_KEY")
            if not api_key:
                return None
            model = os.getenv(f"{prefix}_MODEL", default_model)
            base_url = os.getenv(f"{prefix}_BASE_URL")
            headers: Dict[str, str] = {}
            for key, value in os.environ.items():
                if key.startswith(f"{prefix}_HEADER_"):
                    headers[key[len(prefix) + 8 :]] = value
            return ProviderConfig(api_key=api_key, model=model, base_url=base_url, extra_headers=headers)

        return cls(
            provider=provider,
            openrouter=build_provider("OPENROUTER", "openrouter/auto"),
            gemini=build_provider("GEMINI", "gemini-1.5-pro"),
            chatgpt=build_provider("CHATGPT", "gpt-4o-mini"),
            temperature=float(os.getenv("ASSISTANT_TEMPERATURE", "0.2")),
            max_output_tokens=int(os.getenv("ASSISTANT_MAX_TOKENS", "2048")),
        )


__all__ = ["AssistantConfig", "ProviderConfig"]
