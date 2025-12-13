"""Simple registration handler for the console menu."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from app.config import storage_settings
from app.data_store import JsonStore


registrations_store = JsonStore(storage_settings.registrations_path)


def _normalize_phone(phone: str) -> str:
    """Convert phone numbers to 62-prefixed international format when possible."""

    phone = phone.strip()
    if phone.startswith("+"):
        phone = phone[1:]
    if phone.startswith("0"):
        return "62" + phone[1:]
    return phone


def register_student(
    *,
    student_id: str,
    student_name: str,
    guardian_phone: str,
    branch: str,
) -> dict[str, Any]:
    """Persist a registration entry with timestamp."""

    normalized_phone = _normalize_phone(guardian_phone)
    return registrations_store.update(
        matcher=lambda item: item.get("student_id") == student_id,
        updater=lambda existing: {
            **existing,
            "student_id": student_id,
            "student_name": student_name,
            "guardian_phone": normalized_phone,
            "branch": branch,
            "updated_at": datetime.utcnow().isoformat() if existing else None,
            "registered_at": existing.get("registered_at")
            if existing
            else datetime.utcnow().isoformat(),
        },
    )


def list_students() -> list[dict[str, Any]]:
    """Return all registered students."""

    return registrations_store.all()


def find_student(student_id: str) -> dict[str, Any] | None:
    for student in list_students():
        if student.get("student_id") == student_id:
            return student
    return None
