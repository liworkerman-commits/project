from __future__ import annotations
from typing import List, Dict, Any
from urllib.parse import urlencode
from .base import LLMProvider
from ..conversation import Message

class GeminiProvider(LLMProvider):
    def endpoint(self) -> str:
        model = self.model or "gemini-1.5-pro"
        return self.base_url or f"https://generativelanguage.googleapis.com/v1/models/{model}:generateContent"


    def headers(self) -> Dict[str, str]:
        h = super().headers()
        if getattr(self, 'api_key', None):
            h['x-goog-api-key'] = self.api_key
        return h

    def build_payload(self, messages: List[Message]) -> Dict[str, Any]:
        contents = []
        for m in messages:
            role = "user" if m.role == "user" else "model"
            contents.append({"role": role, "parts": [{"text": m.content}]})
        return {
            "contents": contents,
            "generationConfig": {
                "temperature": float(self.temperature),
                "maxOutputTokens": int(self.max_output_tokens),
            },
        }

    def parse_response(self, data: Dict[str, Any]) -> str:
        return data["candidates"][0]["content"]["parts"][0]["text"]
