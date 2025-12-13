"""Reusable JSON stores to reduce boilerplate around file IO."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Iterable

from app.storage import load_dict, load_json, save_dict, save_json


@dataclass
class JsonStore:
    """Minimal helper for list-based JSON datasets."""

    path_factory: Callable[[], str]
    default: Callable[[], list[dict[str, Any]]] = field(default_factory=lambda: [])

    def path(self) -> str:
        return self.path_factory()

    def all(self) -> list[dict[str, Any]]:
        data = load_json(self.path())
        return data if data else list(self.default())

    def replace(self, rows: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
        rows_list = list(rows)
        save_json(self.path(), rows_list)
        return rows_list

    def append(self, row: dict[str, Any]) -> dict[str, Any]:
        rows = self.all()
        rows.append(row)
        self.replace(rows)
        return row

    def update(self, matcher: Callable[[dict[str, Any]], bool], updater: Callable[[dict[str, Any]], dict[str, Any]]) -> dict[str, Any]:
        rows = self.all()
        for idx, item in enumerate(rows):
            if matcher(item):
                rows[idx] = updater(item)
                self.replace(rows)
                return rows[idx]
        # If not found, append
        new_item = updater({})
        rows.append(new_item)
        self.replace(rows)
        return new_item


@dataclass
class DictStore:
    """Key-value JSON storage for configuration-like data."""

    path_factory: Callable[[], str]
    default: Callable[[], dict[str, Any]] = field(default_factory=lambda: {})

    def path(self) -> str:
        return self.path_factory()

    def load(self) -> dict[str, Any]:
        data = load_dict(self.path())
        return data if data else dict(self.default())

    def save(self, values: dict[str, Any]) -> dict[str, Any]:
        save_dict(self.path(), values)
        return values
