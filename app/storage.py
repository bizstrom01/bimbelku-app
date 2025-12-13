"""Lightweight JSON file storage for demo purposes."""
from __future__ import annotations

import json
import os
from typing import Any

from app.config import storage_settings


def _ensure_base_dir() -> None:
    os.makedirs(storage_settings.base_dir, exist_ok=True)


def load_json(path: str) -> list[dict[str, Any]]:
    _ensure_base_dir()
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path: str, data: list[dict[str, Any]]) -> None:
    _ensure_base_dir()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_dict(path: str) -> dict[str, Any]:
    """Load a dictionary-based JSON file, returning an empty dict when missing."""

    _ensure_base_dir()
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
        return data if isinstance(data, dict) else {}


def save_dict(path: str, data: dict[str, Any]) -> None:
    """Persist a dictionary-based JSON file with pretty-print formatting."""

    _ensure_base_dir()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
