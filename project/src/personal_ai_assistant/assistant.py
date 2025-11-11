from __future__ import annotations
import json, time, logging
from typing import Mapping, Optional, List
import requests

from .config import load_config, AppConfig, ProviderConfig
from .conversation import ConversationHistory, Message
from .providers.base import LLMProvider
from .providers.openrouter import OpenRouterProvider
from .providers.chatgpt import ChatGPTProvider
from .providers.gemini import GeminiProvider
RETRY_STATUS = {429, 500, 502, 503, 504}


def _mask_url(u: str) -> str:
    try:
        import re
        # mask key=... or api_key=... in query string
        return re.sub(r'(?i)([?&](?:key|api_key)=)([^&]+)', r'\1***', u)
    except Exception:
        return u


def _mask_headers(headers: Mapping[str, str]) -> Mapping[str, str]:
    masked = dict(headers)
    for key in list(masked.keys()):
        lk = key.lower()
        if lk in ("authorization", "x-api-key"):
            val = masked[key]
            if not val:
                continue
            if val.startswith("Bearer "):
                token = val.split(" ", 1)[1]
                masked[key] = "Bearer " + (token[:6] + "***" if len(token) > 6 else "***")
            else:
                masked[key] = (val[:6] + "***") if len(val) > 6 else "***"
    return masked

class PersonalAIAssistant:
    def __init__(self) -> None:
        self.cfg: AppConfig = load_config()
        self.history = ConversationHistory(max_messages=20)
        self._providers: List[LLMProvider] = self._init_providers_in_order()

    def _init_providers_in_order(self) -> List[LLMProvider]:
        chain = ["openrouter", "gemini", "chatgpt"]
        primary = self.cfg.provider if self.cfg.provider in chain else chain[0]
        order = [primary] + [p for p in chain if p != primary]

        def build(name: str, pc: ProviderConfig) -> LLMProvider:
            common = dict(
                api_key=pc.api_key,
                model=pc.model,
                base_url=pc.base_url,
                temperature=self.cfg.temperature,
                max_output_tokens=self.cfg.max_output_tokens,
                extra_headers=pc.extra_headers,
            )
            if name == "openrouter":
                return OpenRouterProvider(name="openrouter", **common)  # type: ignore
            if name == "gemini":
                return GeminiProvider(name="gemini", **common)  # type: ignore
            if name == "chatgpt":
                return ChatGPTProvider(name="chatgpt", **common)  # type: ignore
            raise ValueError(f"Unknown provider: {name}")

        providers: List[LLMProvider] = []
        for n in order:
            pc = getattr(self.cfg, n)
            providers.append(build(n, pc))
        return providers

    def _post_with_retries(self, provider: LLMProvider, payload: Mapping[str, object]) -> str:
        url = provider.endpoint()
        headers = provider.headers()
        masked = _mask_headers(headers)
        last_err: Optional[Exception] = None

        for attempt in range(1, 4):
            try:
                logging.info("POST %s (attempt %d) headers=%s", _mask_url(url), attempt, masked)
                resp = requests.post(url, headers=headers, data=json.dumps(payload), timeout=30)
                if resp.status_code in RETRY_STATUS:
                    raise requests.HTTPError(f"retryable status {resp.status_code}", response=resp)
                resp.raise_for_status()
                return provider.parse_response(resp.json())
            except (requests.Timeout, requests.ConnectionError, requests.HTTPError) as e:
                last_err = e
                if attempt < 3:
                    time.sleep(2 ** (attempt - 1))
                    continue
                break
        raise RuntimeError(f"{provider.name} failed after retries: {last_err}")

    def ask(self, user_text: str) -> str:
        self.history.add("user", user_text)
        messages = self.history.as_sequence()
        last_error: Optional[Exception] = None

        for provider in self._providers:
            try:
                payload = provider.build_payload(messages)
                reply = self._post_with_retries(provider, payload)
                self.history.add("assistant", reply)
                return reply
            except Exception as e:
                last_error = e
                logging.warning("Provider %s failed, trying next: %s", provider.name, e)
                continue

        raise RuntimeError(f"All providers failed: {last_error}")
