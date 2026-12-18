"""Persistent JSON history for dashboard and CLI simulations."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_HISTORY_PATH = Path("simulation_history.json")


def append_history(
    record: dict[str, Any],
    *,
    path: str | Path = DEFAULT_HISTORY_PATH,
    limit: int = 100,
) -> list[dict[str, Any]]:
    """Append one simulation record and retain only the latest limit records."""
    if limit <= 0:
        raise ValueError("limit must be positive")

    history_path = Path(path)
    history: list[dict[str, Any]] = []
    if history_path.exists():
        with history_path.open("r", encoding="utf-8") as handle:
            loaded = json.load(handle)
        if not isinstance(loaded, list):
            raise ValueError("history file must contain a JSON list")
        history = loaded

    stored = dict(record)
    stored.setdefault(
        "timestamp",
        datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )
    history.append(stored)
    history = history[-limit:]

    with history_path.open("w", encoding="utf-8") as handle:
        json.dump(history, handle, indent=2)
    return history


def load_history(
    *,
    path: str | Path = DEFAULT_HISTORY_PATH,
) -> list[dict[str, Any]]:
    """Load history or return an empty list if no history exists."""
    history_path = Path(path)
    if not history_path.exists():
        return []
    with history_path.open("r", encoding="utf-8") as handle:
        history = json.load(handle)
    if not isinstance(history, list):
        raise ValueError("history file must contain a JSON list")
    return history
