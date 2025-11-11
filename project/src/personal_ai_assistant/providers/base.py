from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Dict, Any, Mapping
from ..conversation import Message

@dataclass
class LLMProvider:
    name: str
    api_key: str | None = None
    model: str | None = None
    base_url: str | None = None
    temperature: float = 0.2
    max_output_tokens: int = 2048
    extra_headers: Dict[str, str] = field(default_factory=dict)

    def endpoint(self) -> str:
        raise NotImplementedError

    def headers(self) -> Dict[str, str]:
        headers: Dict[str, str] = {"Content-Type": "application/json"}
        headers.update(self.extra_headers or {})
        return headers

    def build_payload(self, messages: List[Message]) -> Dict[str, Any]:
        raise NotImplementedError

    def parse_response(self, data: Mapping[str, Any]) -> str:
        raise NotImplementedError
