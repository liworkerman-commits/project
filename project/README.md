# Personal AI Assistant

## Quick start (CLI)

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\Activate.ps1
pip install -U pip
pip install -e .
cp .env.example .env
mkdir -p workspace
pai-assistant --once "Привет! Скажи одно слово."
```

**Фичи:**
- Песочница файлов (`ASSISTANT_WORKDIR`), защита от traversal/symlink.
- Фолбэк провайдеров (OpenRouter → Gemini → ChatGPT) с ретраями на 429/5xx/timeout.
- Ограничение контекста (по сообщениями), `TTL/prune` API.
- Пример `requirements.txt` и `pyproject.toml`.
- `.env.example` без секретов.
```

