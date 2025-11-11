

def _mask_url(u: str) -> str:
    try:
        import re
        # mask key=... or api_key=... in query string
        return re.sub(r'(?i)([?&](?:key|api_key)=)([^&]+)', r'\1***', u)
    except Exception:
        return u
"""Core assistant orchestration logic."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Dict, Mapping, Optional, Type

import requests

from .config import AssistantConfig, ProviderConfig
from .conversation import ConversationHistory, Message
from .providers.base import LLMProvider
from .providers.chatgpt import ChatGPTProvider
from .providers.gemini import GeminiProvider
from .providers.openrouter import OpenRouterProvider
from .tools import TaskRouter


_PROVIDER_MAP: Dict[str, Type[LLMProvider]] = {
    OpenRouterProvider.name: OpenRouterProvider,
    GeminiProvider.name: GeminiProvider,
    ChatGPTProvider.name: ChatGPTProvider,
}


@dataclass
class AssistantState:
    history: ConversationHistory = field(default_factory=ConversationHistory)
    tool_transcript: list[Message] = field(default_factory=list)

    def log_tool_interaction(self, prompt: str, response: str) -> None:
        """Record tool interactions without polluting the provider transcript."""

        self.tool_transcript.append(Message(role="user", content=prompt))
        self.tool_transcript.append(Message(role="assistant", content=response))


class PersonalAIAssistant:
    """High-level orchestrator that talks to LLM providers and local tools."""

    def __init__(self, config: AssistantConfig, state: Optional[AssistantState] = None) -> None:
        self.config = config
        self.state = state or AssistantState()
        self.router = TaskRouter()
        self.provider = self._build_provider(config.provider)

    def _build_provider(self, provider_name: str) -> LLMProvider:
        provider_name = provider_name.lower()
        if provider_name not in _PROVIDER_MAP:
            raise ValueError(f"Unknown provider '{provider_name}'. Допустимые значения: {', '.join(_PROVIDER_MAP)}")
        provider_cls = _PROVIDER_MAP[provider_name]
        provider_config = getattr(self.config, provider_name, None)
        if not isinstance(provider_config, ProviderConfig):
            raise ValueError(f"API ключ для провайдера '{provider_name}' не найден в конфигурации")
        return provider_cls(
            provider_config,
            temperature=self.config.temperature,
            max_output_tokens=self.config.max_output_tokens,
        )

    def ask(self, prompt: str) -> str:
        """Handle a user prompt, potentially routing to tools or an LLM."""

        tool_response = self.router.handle(prompt)
        if tool_response is not None:
            self.state.log_tool_interaction(prompt, tool_response)
            return tool_response

        self.state.history.add("user", prompt)
        payload = self.provider.build_payload(self.state.history.as_sequence())
        response_text = self._call_provider(payload)
        self.state.history.add("assistant", response_text)
        return response_text

    def _call_provider(self, payload: Mapping[str, object]) -> str:
        response = requests.post(
            self.provider.endpoint(),
            headers=self.provider.headers(),
            data=json.dumps(payload),
            timeout=60,
        )
        response.raise_for_status()
        return self.provider.parse_response(response.json())

    def reset(self) -> None:
        """Clear conversation history."""

        self.state = AssistantState()


__all__ = ["PersonalAIAssistant", "AssistantState"]
