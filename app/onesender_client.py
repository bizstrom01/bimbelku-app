"""Thin Onesender HTTP client for sending WhatsApp notifications."""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

import requests

from app.config import OneSenderSettings, onesender_settings
from app.config import storage_settings
from app.data_store import DictStore, JsonStore

logger = logging.getLogger(__name__)
_config_store = DictStore(storage_settings.onesender_settings_path)
_logs_store = JsonStore(storage_settings.logs_path)


def _format_time(dt: datetime) -> str:
    return dt.strftime("%d/%m/%Y %H:%M")


def send_whatsapp_message(phone: str, message: str) -> dict[str, Any]:
    """Send a text message via Onesender's message API.

    ``phone`` should be the recipient's WhatsApp number in international
    format without plus (e.g., ``62812xxxx``), not the Device ID.

    For accounts whose dashboard only shows **Phone number** and not a
    dedicated Device ID, set ``ONESENDER_PHONE_NUMBER`` (or
    ``ONESENDER_SENDER_PHONE``); it will be reused as ``device_id`` in the
    payload to match Onesender's API requirement.

    See: https://documenter.getpostman.com/view/11282121/Uyr8md8U
    """

    settings = current_settings()
    base = settings.api_url.rstrip("/")
    url = f"{base}/messages"
    payload = {
        "device_id": settings.device_id,
        "message": message,
        "phone": phone,
    }
    logger.debug("Sending message to %s: %s", phone, payload)
    response = requests.post(url, json=payload, headers=settings.headers(), timeout=10)
    response.raise_for_status()
    return response.json()


def current_settings() -> OneSenderSettings:
    """Merge persisted admin overrides with environment defaults."""

    overrides = _config_store.load()
    return OneSenderSettings(
        api_url=overrides.get("api_url", onesender_settings.api_url),
        token=overrides.get("token", onesender_settings.token),
        device_id=overrides.get("device_id", onesender_settings.device_id),
        sender_phone=overrides.get("sender_phone")
        or overrides.get("phone_number")
        or onesender_settings.sender_phone,
    )


def persist_settings(settings: dict[str, Any]) -> dict[str, Any]:
    """Persist Onesender settings provided by an admin panel."""

    return _config_store.save(settings)


def load_saved_settings() -> dict[str, Any]:
    """Return raw Onesender settings saved by an admin (or empty when missing)."""

    return _config_store.load()


def log_notification(entry: dict[str, Any]) -> None:
    _logs_store.append(entry)


def list_notification_logs() -> list[dict[str, Any]]:
    """Return notification log entries."""

    return _logs_store.all()


def send_attendance_notification(
    *,
    student_name: str,
    guardian_phone: str,
    branch: str,
    class_name: str,
    status: str,
    session_time: datetime,
) -> dict[str, Any]:
    """Send an attendance notification to the guardian."""

    message = (
        f"Halo, kehadiran {student_name} di cabang {branch} kelas {class_name} "
        f"pada {_format_time(session_time)}: {status}."
    )
    result = send_whatsapp_message(guardian_phone, message)
    log_notification(
        {
            "type": "attendance",
            "student_name": student_name,
            "branch": branch,
            "class_name": class_name,
            "status": status,
            "session_time": session_time.isoformat(),
            "guardian_phone": guardian_phone,
            "response": result,
        }
    )
    return result


def send_invoice_notification(
    *,
    student_name: str,
    guardian_phone: str,
    branch: str,
    amount: float,
    due_date: datetime,
    invoice_number: str,
    payment_link: str | None = None,
) -> dict[str, Any]:
    """Send an invoice notification to the guardian."""

    due_text = _format_time(due_date)
    message = (
        f"Tagihan #{invoice_number} untuk {student_name} (cabang {branch}) sebesar Rp{amount:,.0f}. "
        f"Jatuh tempo {due_text}."
    )
    if payment_link:
        message += f" Bayar di: {payment_link}"

    result = send_whatsapp_message(guardian_phone, message)
    log_notification(
        {
            "type": "invoice",
            "student_name": student_name,
            "branch": branch,
            "amount": amount,
            "due_date": due_date.isoformat(),
            "invoice_number": invoice_number,
            "guardian_phone": guardian_phone,
            "payment_link": payment_link,
            "response": result,
        }
    )
    return result
