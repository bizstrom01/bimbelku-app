"""Invoice creation and WhatsApp billing reminders."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from app.config import storage_settings
from app.data_store import JsonStore
from app.onesender_client import send_invoice_notification


invoice_store = JsonStore(storage_settings.invoices_path)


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

    entry = {
        "invoice_number": invoice_number,
        "student_id": student_id,
        "student_name": student_name,
        "branch": branch,
        "guardian_phone": guardian_phone,
        "amount": amount,
        "due_date": due_date.isoformat(),
        "payment_link": payment_link,
        "status": "Belum Lunas",
        "created_at": datetime.utcnow().isoformat(),
    }
    invoice_store.append(entry)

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


def list_invoices() -> list[dict[str, Any]]:
    return invoice_store.all()


def list_outstanding_invoices() -> list[dict[str, Any]]:
    return [inv for inv in list_invoices() if inv.get("status", "Belum Lunas") != "Lunas"]


def send_invoice_reminder(invoice_number: str) -> dict[str, Any]:
    invoices = list_invoices()
    invoice = next((i for i in invoices if i.get("invoice_number") == invoice_number), None)
    if not invoice:
        raise ValueError("Invoice tidak ditemukan")

    # Reuse the stored data to send a reminder
    due_date_raw = invoice.get("due_date")
    due_date = (
        datetime.fromisoformat(due_date_raw)
        if isinstance(due_date_raw, str)
        else datetime.utcnow()
    )

    result = send_invoice_notification(
        student_name=invoice.get("student_name", ""),
        guardian_phone=invoice.get("guardian_phone", ""),
        branch=invoice.get("branch", ""),
        amount=float(invoice.get("amount", 0)),
        due_date=due_date,
        invoice_number=invoice_number,
        payment_link=invoice.get("payment_link"),
    )

    invoice.setdefault("reminders", []).append(
        {"sent_at": datetime.utcnow().isoformat(), "response": result}
    )
    invoice_store.replace(invoices)
    return {"invoice": invoice, "notification": result}
