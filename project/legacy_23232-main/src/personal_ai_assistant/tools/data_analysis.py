"""Lightweight data analysis helpers."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path
from typing import Dict, List


def summarize_csv(path: str, *, max_rows: int = 1000) -> Dict[str, object]:
    target = Path(path).expanduser().resolve()
    if not target.exists() or not target.is_file():
        raise FileNotFoundError(f"File not found: {target}")

    summary: Dict[str, object] = {"path": str(target), "rows_read": 0, "columns": []}
    column_counters: Dict[str, Counter[str]] = {}

    with target.open(newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        if reader.fieldnames is None:
            raise ValueError("CSV file missing header row")
        summary["columns"] = reader.fieldnames
        for row in reader:
            summary["rows_read"] += 1
            if summary["rows_read"] > max_rows:
                break
            for column in reader.fieldnames:
                value = row.get(column, "")
                column_counters.setdefault(column, Counter())[value] += 1

    top_values = {
        column: counter.most_common(3)
        for column, counter in column_counters.items()
    }
    summary["top_values"] = top_values
    return summary


def word_count(path: str) -> Dict[str, int]:
    target = Path(path).expanduser().resolve()
    if not target.exists() or not target.is_file():
        raise FileNotFoundError(f"File not found: {target}")
    text = target.read_text(encoding="utf-8")
    strip_chars = ".,!?:;\"'()[]{}<>"
    words = [word.strip(strip_chars).lower() for word in text.split() if word]
    counts: Counter[str] = Counter(words)
    return {
        "total_words": len(words),
        "unique_words": len(counts),
        "top_words": counts.most_common(10),
    }


__all__ = ["summarize_csv", "word_count"]
