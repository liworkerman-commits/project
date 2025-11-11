"""Task router that interprets simple user commands."""
from __future__ import annotations

import json
from typing import Optional

from . import data_analysis, file_manager, reminders


class TaskRouter:
    """Parse slash-commands and execute matching tools."""

    def handle(self, text: str) -> Optional[str]:
        text = text.strip()
        if not text.startswith("/"):
            return None
        parts = text.split(maxsplit=2)
        command = parts[0].lower()

        if command == "/files":
            return self._handle_files(parts)
        if command == "/reminders":
            return self._handle_reminders(parts)
        if command == "/analyze":
            return self._handle_analyze(parts)
        if command == "/help":
            return self._help()
        return "Неизвестная команда. Введите /help для справки."

    def _handle_files(self, parts: list[str]) -> str:
        if len(parts) < 2:
            return "Использование: /files [list|read|write] ..."
        action = parts[1].lower()
        if action == "list":
            if len(parts) < 3:
                return "Укажите путь: /files list <path>"
            try:
                items = file_manager.list_directory(parts[2])
            except Exception as exc:  # noqa: BLE001 - surface user friendly error
                return f"Ошибка при чтении каталога: {exc}"
            return "\n".join(items) or "Каталог пуст."
        if action == "read":
            if len(parts) < 3:
                return "Укажите путь: /files read <path>"
            try:
                return file_manager.read_file(parts[2])
            except Exception as exc:  # noqa: BLE001
                return f"Ошибка при чтении файла: {exc}"
        if action == "write":
            if len(parts) < 3:
                return "Использование: /files write <path> <content>"
            subparts = parts[2].split(maxsplit=1)
            if len(subparts) < 2:
                return "Укажите путь и содержимое: /files write <path> <content>"
            path, content = subparts
            try:
                return file_manager.write_file(path, content)
            except Exception as exc:  # noqa: BLE001
                return f"Ошибка при записи файла: {exc}"
        return "Неизвестная операция /files."

    def _handle_reminders(self, parts: list[str]) -> str:
        if len(parts) < 2:
            return "Использование: /reminders [add|list|clear]"
        action = parts[1].lower()
        if action == "add":
            if len(parts) < 3:
                return "Укажите текст напоминания: /reminders add <text>"
            reminder = reminders.add_reminder(parts[2])
            return f"Напоминание добавлено ({reminder.created_at}): {reminder.message}"
        if action == "list":
            all_reminders = reminders.list_reminders()
            if not all_reminders:
                return "Напоминаний нет."
            lines = [f"- [{item.created_at}] {item.message}" for item in all_reminders]
            return "\n".join(lines)
        if action == "clear":
            reminders.clear_reminders()
            return "Все напоминания удалены."
        return "Неизвестная операция /reminders."

    def _handle_analyze(self, parts: list[str]) -> str:
        if len(parts) < 2:
            return "Использование: /analyze [csv|words] <path>"
        action = parts[1].lower()
        if action == "csv":
            if len(parts) < 3:
                return "Укажите путь к CSV: /analyze csv <path>"
            try:
                summary = data_analysis.summarize_csv(parts[2])
            except Exception as exc:  # noqa: BLE001
                return f"Ошибка анализа CSV: {exc}"
            return json.dumps(summary, ensure_ascii=False, indent=2)
        if action == "words":
            if len(parts) < 3:
                return "Укажите путь к файлу: /analyze words <path>"
            try:
                summary = data_analysis.word_count(parts[2])
            except Exception as exc:  # noqa: BLE001
                return f"Ошибка анализа текста: {exc}"
            return json.dumps(summary, ensure_ascii=False, indent=2)
        return "Неизвестная операция /analyze."

    def _help(self) -> str:
        return (
            "Доступные команды:\n"
            "  /files list <path> — показать содержимое каталога.\n"
            "  /files read <path> — прочитать файл.\n"
            "  /files write <path> <content> — записать файл.\n"
            "  /reminders add <text> — добавить напоминание.\n"
            "  /reminders list — показать напоминания.\n"
            "  /reminders clear — очистить напоминания.\n"
            "  /analyze csv <path> — анализ CSV-файла.\n"
            "  /analyze words <path> — подсчет слов.\n"
        )


__all__ = ["TaskRouter"]
