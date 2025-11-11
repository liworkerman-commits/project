from __future__ import annotations
import os
from dataclasses import dataclass, field
from typing import Optional, Dict

# Try to auto-load .env if python-dotenv is installed
try:
    from dotenv import load_dotenv  # type: ignore
    load_dotenv(override=False)
except Exception:
    pass

@dataclass
class ProviderConfig:
    api_key: Optional[str] = None
    model: Optional[str] = None
    base_url: Optional[str] = None
    extra_headers: Dict[str, str] = field(default_factory=dict)

@dataclass
class AppConfig:
    provider: str = "openrouter"  # openrouter|gemini|chatgpt
    temperature: float = 0.2
    max_output_tokens: int = 2048
    openrouter: ProviderConfig = field(default_factory=ProviderConfig)
    gemini: ProviderConfig = field(default_factory=ProviderConfig)
    chatgpt: ProviderConfig = field(default_factory=ProviderConfig)
    workdir: str = os.path.abspath(os.getenv("ASSISTANT_WORKDIR", "./workspace"))

def _load_provider(prefix: str, api_key_env: str) -> ProviderConfig:
    api_key = os.getenv(api_key_env) or os.getenv(f"{prefix}_API_KEY")
    model = os.getenv(f"{prefix}_MODEL")
    base = os.getenv(f"{prefix}_BASE_URL")
    extra_headers: Dict[str, str] = {}
    for k, v in os.environ.items():
        if k.startswith(f"{prefix}_HEADER_"):
            header_name = k[len(f"{prefix}_HEADER_"):].replace("_", "-")
            extra_headers[header_name] = v
    return ProviderConfig(api_key=api_key, model=model, base_url=base, extra_headers=extra_headers)

def load_config() -> AppConfig:
    cfg = AppConfig()
    cfg.provider = os.getenv("ASSISTANT_PROVIDER", cfg.provider).strip().lower()
    cfg.temperature = float(os.getenv("ASSISTANT_TEMPERATURE", cfg.temperature))
    cfg.max_output_tokens = int(os.getenv("ASSISTANT_MAX_TOKENS", cfg.max_output_tokens))
    cfg.openrouter = _load_provider("OPENROUTER", "OPENROUTER_API_KEY")
    cfg.gemini     = _load_provider("GEMINI",     "GEMINI_API_KEY")
    openai_conf = _load_provider("OPENAI", "OPENAI_API_KEY")
    cfg.chatgpt = openai_conf
    return cfg
