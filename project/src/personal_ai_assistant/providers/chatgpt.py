
from __future__ import annotations
from typing import List, Dict, Any
from .base import LLMProvider
from ..conversation import Message

class ChatGPTProvider(LLMProvider):
    def endpoint(self) -> str:
        return self.base_url or "https://api.openai.com/v1/chat/completions"

    def headers(self) -> Dict[str, str]:
        h = super().headers()
        if self.api_key:
            h["Authorization"] = f"Bearer {self.api_key}"
        return h

    def build_payload(self, messages: List[Message]) -> Dict[str, Any]:
        return {
            "model": self.model or "gpt-4o-mini",
            "temperature": self.temperature,
            "max_tokens": self.max_output_tokens,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
        }

    def parse_response(self, data: Dict[str, Any]) -> str:
        return data["choices"][0]["message"]["content"]
