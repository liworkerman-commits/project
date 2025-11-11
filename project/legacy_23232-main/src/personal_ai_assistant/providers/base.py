"""Abstract provider interface."""
from __future__ import annotations

import abc
from typing import Iterable, Mapping, MutableMapping

from ..conversation import Message


class LLMProvider(abc.ABC):
    """Interface shared across all LLM providers."""

    name: str

    def __init__(self, *, temperature: float = 0.2, max_output_tokens: int = 2048) -> None:
        self.temperature = temperature
        self.max_output_tokens = max_output_tokens

    @abc.abstractmethod
    def build_payload(self, messages: Iterable[Message]) -> MutableMapping[str, object]:
        """Create the provider-specific payload."""

    @abc.abstractmethod
    def headers(self) -> Mapping[str, str]:
        """Return HTTP headers required for the provider."""

    @abc.abstractmethod
    def endpoint(self) -> str:
        """Return the HTTP endpoint."""

    @abc.abstractmethod
    def parse_response(self, response_json: Mapping[str, object]) -> str:
        """Extract text output from the provider response."""


__all__ = ["LLMProvider"]
