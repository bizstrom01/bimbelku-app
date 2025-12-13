"""Simple registration handler for the console menu."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from app.config import storage_settings
from app.storage import load_json, save_json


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

    registrations = load_json(storage_settings.registrations_path())
    normalized_phone = _normalize_phone(guardian_phone)
    # Update existing student if ID matches, otherwise append.
    for item in registrations:
        if item.get("student_id") == student_id:
            item.update(
                {
                    "student_name": student_name,
                    "guardian_phone": normalized_phone,
                    "branch": branch,
                }
            )
            item["updated_at"] = datetime.utcnow().isoformat()
            save_json(storage_settings.registrations_path(), registrations)
            return item

    entry = {
        "student_id": student_id,
        "student_name": student_name,
        "guardian_phone": normalized_phone,
        "branch": branch,
        "registered_at": datetime.utcnow().isoformat(),
    }
    registrations.append(entry)
    save_json(storage_settings.registrations_path(), registrations)
    return entry


def list_students() -> list[dict[str, Any]]:
    """Return all registered students."""

    return load_json(storage_settings.registrations_path())


def find_student(student_id: str) -> dict[str, Any] | None:
    for student in list_students():
        if student.get("student_id") == student_id:
            return student
    return None
