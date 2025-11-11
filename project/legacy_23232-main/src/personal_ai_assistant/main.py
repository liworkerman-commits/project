"""Command line entry point for the assistant."""
from __future__ import annotations

import argparse
import os
import sys
from typing import Optional

from .assistant import PersonalAIAssistant
from .utils.logging import install_redaction_filter
from .config import AssistantConfig


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Персонализированный ИИ ассистент")
    parser.add_argument(
        "--provider",
        choices=["openrouter", "gemini", "chatgpt"],
        help="Переопределить провайдера LLM (по умолчанию из переменной ASSISTANT_PROVIDER)",
    )
    parser.add_argument(
        "--system-prompt",
        help="Добавить системную инструкцию для модели",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        help="Изменить температуру генерации",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        help="Ограничение количества возвращаемых токенов",
    )
    parser.add_argument(
        "--non-interactive",
        action="store_true",
        help="Прочитать подсказку из стандартного ввода и завершить работу",
    )
    return parser


def run(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.provider:
        os.environ["ASSISTANT_PROVIDER"] = args.provider
    if args.temperature is not None:
        os.environ["ASSISTANT_TEMPERATURE"] = str(args.temperature)
    if args.max_tokens is not None:
        os.environ["ASSISTANT_MAX_TOKENS"] = str(args.max_tokens)

    config = AssistantConfig.from_env()
    assistant = PersonalAIAssistant(config)

    if args.system_prompt:
        assistant.state.history.system_prompt(args.system_prompt)

    if args.non_interactive:
        prompt = sys.stdin.read().strip()
        if not prompt:
            print("Пустой ввод", file=sys.stderr)
            return 1
        print(assistant.ask(prompt))
        return 0

    print("Введите /help для справки по командам. Ctrl+C для выхода.")
    try:
        while True:
            prompt = input("Вы: ").strip()
            if not prompt:
                continue
            if prompt.lower() in {"/exit", "/quit"}:
                break
            try:
                response = assistant.ask(prompt)
            except Exception as exc:  # noqa: BLE001
                print(f"Ошибка: {exc}")
                continue
            print(f"ИИ: {response}")
    except KeyboardInterrupt:
        print("\nЗавершение работы...")
    return 0


if __name__ == "__main__":  # pragma: no cover - CLI entry point
    raise SystemExit(run())
