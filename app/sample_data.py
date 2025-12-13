"""Seed minimal demo data so the UI is not empty on first run."""
from __future__ import annotations

from datetime import datetime, timedelta

from app.config import storage_settings
from app.storage import load_json, save_json


def ensure_seed_data() -> None:
    """Populate registrations and invoices when they are empty."""

    _seed_registrations()
    _seed_invoices()


def _seed_registrations() -> None:
    registrations = load_json(storage_settings.registrations_path())
    if registrations:
        return

    registrations.extend(
        [
            {
                "student_id": "STD-001",
                "student_name": "Alya Pratama",
                "guardian_phone": "6285359055584",  # 085359055584
                "branch": "Cabang Pusat",
                "registered_at": datetime.utcnow().isoformat(),
            },
            {
                "student_id": "STD-002",
                "student_name": "Rafi Ramadhan",
                "guardian_phone": "6282225420732",  # 082225420732
                "branch": "Cabang Timur",
                "registered_at": datetime.utcnow().isoformat(),
            },
        ]
    )
    save_json(storage_settings.registrations_path(), registrations)


def _seed_invoices() -> None:
    invoices = load_json(storage_settings.invoices_path())
    if invoices:
        return

    now = datetime.utcnow()
    invoices.extend(
        [
            {
                "invoice_number": "INV-001",
                "student_id": "STD-001",
                "student_name": "Alya Pratama",
                "branch": "Cabang Pusat",
                "guardian_phone": "6285359055584",
                "amount": 350000,
                "due_date": (now + timedelta(days=3)).isoformat(),
                "payment_link": "https://contoh-pembayaran.com/pay/INV-001",
                "status": "Belum Lunas",
                "created_at": now.isoformat(),
            },
            {
                "invoice_number": "INV-002",
                "student_id": "STD-002",
                "student_name": "Rafi Ramadhan",
                "branch": "Cabang Timur",
                "guardian_phone": "6282225420732",
                "amount": 420000,
                "due_date": (now + timedelta(days=5)).isoformat(),
                "payment_link": "https://contoh-pembayaran.com/pay/INV-002",
                "status": "Belum Lunas",
                "created_at": now.isoformat(),
            },
        ]
    )
    save_json(storage_settings.invoices_path(), invoices)

