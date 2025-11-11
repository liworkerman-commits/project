# Персонализированный ИИ ассистент

Проект предоставляет каркас для настольного ассистента, который может работать с тремя популярными LLM-провайдерами: [OpenRouter](https://openrouter.ai/), [Google Gemini](https://ai.google.dev/), и [OpenAI ChatGPT](https://platform.openai.com/). Ассистент хранит контекст диалога, поддерживает локальные команды для работы с файлами, напоминаниями и простым анализом данных.

## Возможности

- Поддержка трех провайдеров LLM (OpenRouter, Gemini, ChatGPT).
- Управление контекстом диалога и системными инструкциями.
- Локальные команды для:
  - работы с файлами (`/files`),
  - напоминаний (`/reminders`),
  - легкого анализа данных (`/analyze`).
- CLI-режим с интерактивным и пакетным запуском.

## Установка

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

## Настройка окружения

Ассистент читает конфигурацию из переменных окружения. Минимальный набор:

```bash
# выбираем провайдера (openrouter | gemini | chatgpt)
export ASSISTANT_PROVIDER=openrouter

# OpenRouter
export OPENROUTER_API_KEY="..."
# опционально:
# export OPENROUTER_MODEL="openrouter/auto"
# export OPENROUTER_BASE_URL="https://openrouter.ai/api/v1/chat/completions"

# Gemini
export GEMINI_API_KEY="..."
# export GEMINI_MODEL="gemini-1.5-pro"

# ChatGPT (OpenAI)
export CHATGPT_API_KEY="..."
# export CHATGPT_MODEL="gpt-4o-mini"
```

Дополнительно доступны параметры:

- `ASSISTANT_TEMPERATURE` — температура генерации (по умолчанию `0.2`).
- `ASSISTANT_MAX_TOKENS` — ограничение на количество выдаваемых токенов (по умолчанию `2048`).
- Для кастомных HTTP-заголовков используйте переменные вида `<PROVIDER>_HEADER_X_CUSTOM=значение`.

## Запуск

```bash
python -m personal_ai_assistant.main --provider openrouter
```

При запуске без аргумента `--non-interactive` приложение переходит в интерактивный режим. Доступные команды:

- `/help` — показать справку.
- `/files list <path>` — вывести содержимое каталога.
- `/files read <path>` — прочитать файл (с ограничением по размеру).
- `/files write <path> <content>` — записать файл.
- `/reminders add <text>` — создать напоминание.
- `/reminders list` — показать сохранённые напоминания.
- `/reminders clear` — очистить все напоминания.
- `/analyze csv <path>` — подсводка по CSV-файлу.
- `/analyze words <path>` — статистика по словам в тексте.

Для пакетного вызова можно передать запрос через стандартный ввод:

```bash
echo "Придумай мотивационную цитату" | python -m personal_ai_assistant.main --non-interactive
```

## Архитектура

- `personal_ai_assistant.config` — чтение конфигурации из переменных окружения.
- `personal_ai_assistant.conversation` — управление историей сообщений.
- `personal_ai_assistant.providers` — адаптеры для OpenRouter, Gemini, ChatGPT.
- `personal_ai_assistant.assistant` — главная логика ассистента и вызовы API.
- `personal_ai_assistant.tools` — локальные инструменты (файлы, напоминания, анализ данных).
- `personal_ai_assistant.main` — CLI-интерфейс.

## Дальнейшие шаги

- Добавить unit-тесты и автоматизированные проверки.
- Реализовать GUI (например, на Qt или Electron).
- Интегрировать планировщик для напоминаний и внешние календари.
