"""Simple registration handler for the console menu."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from app.config import storage_settings
from app.storage import load_json, save_json


def register_student(
    *,
    student_id: str,
    student_name: str,
    guardian_phone: str,
    branch: str,
) -> dict[str, Any]:
    """Persist a registration entry with timestamp."""

    registrations = load_json(storage_settings.registrations_path())
    entry = {
        "student_id": student_id,
        "student_name": student_name,
        "guardian_phone": guardian_phone,
        "branch": branch,
        "registered_at": datetime.utcnow().isoformat(),
    }
    registrations.append(entry)
    save_json(storage_settings.registrations_path(), registrations)
    return entry
