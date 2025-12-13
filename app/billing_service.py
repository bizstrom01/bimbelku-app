"""Invoice creation and WhatsApp billing reminders."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from app.config import storage_settings
from app.onesender_client import send_invoice_notification
from app.storage import load_json, save_json


def create_invoice(
    *,
    invoice_number: str,
    student_id: str,
    student_name: str,
    guardian_phone: str,
    branch: str,
    amount: float,
    due_date: datetime,
    payment_link: str | None = None,
) -> dict[str, Any]:
    """Persist an invoice and notify the guardian via WhatsApp."""

    invoices = load_json(storage_settings.invoices_path())
    entry = {
        "invoice_number": invoice_number,
        "student_id": student_id,
        "student_name": student_name,
        "branch": branch,
        "amount": amount,
        "due_date": due_date.isoformat(),
        "payment_link": payment_link,
    }
    invoices.append(entry)
    save_json(storage_settings.invoices_path(), invoices)

    notification_result = send_invoice_notification(
        student_name=student_name,
        guardian_phone=guardian_phone,
        branch=branch,
        amount=amount,
        due_date=due_date,
        invoice_number=invoice_number,
        payment_link=payment_link,
    )

    return {"invoice": entry, "notification": notification_result}
