"""Attendance recording and WhatsApp notification triggers."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from app.config import storage_settings
from app.onesender_client import send_attendance_notification
from app.registration_service import find_student
from app.storage import load_json, save_json


def record_attendance(
    *,
    student_id: str,
    student_name: str,
    guardian_phone: str,
    branch: str,
    class_name: str,
    status: str,
    session_time: datetime,
    ) -> dict[str, Any]:
    """Persist an attendance record and notify the guardian via WhatsApp."""

    attendance = load_json(storage_settings.attendance_path())
    entry = {
        "student_id": student_id,
        "student_name": student_name,
        "branch": branch,
        "class_name": class_name,
        "status": status,
        "session_time": session_time.isoformat(),
    }
    attendance.append(entry)
    save_json(storage_settings.attendance_path(), attendance)

    notification_result = send_attendance_notification(
        student_name=student_name,
        guardian_phone=guardian_phone,
        branch=branch,
        class_name=class_name,
        status=status,
        session_time=session_time,
    )
    return {"attendance": entry, "notification": notification_result}


def record_bulk_attendance(
    *,
    student_ids: list[str],
    status: str = "Hadir",
    class_name: str = "Reguler",
    session_time: datetime | None = None,
) -> dict[str, Any]:
    """Record attendance for multiple students based on existing registrations."""

    session_time = session_time or datetime.utcnow()
    successes: list[dict[str, Any]] = []
    missing: list[str] = []

    for student_id in student_ids:
        student = find_student(student_id)
        if not student:
            missing.append(student_id)
            continue

        result = record_attendance(
            student_id=student_id,
            student_name=student.get("student_name", student_id),
            guardian_phone=student.get("guardian_phone", ""),
            branch=student.get("branch", "-"),
            class_name=class_name,
            status=status,
            session_time=session_time,
        )
        successes.append(result)

    return {"recorded": successes, "missing": missing, "session_time": session_time.isoformat()}
