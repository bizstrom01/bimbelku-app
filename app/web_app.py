"""FastAPI web backend with simple mobile-friendly frontend for Bimbelku."""
from __future__ import annotations

from datetime import datetime
from typing import Any

import requests
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, validator

from app.attendance_service import record_attendance, record_bulk_attendance
from app.billing_service import (
    create_invoice,
    list_outstanding_invoices,
    send_invoice_reminder,
)
from app.config import storage_settings
from app.onesender_client import current_settings, persist_settings
from app.registration_service import list_students, register_student
from app.sample_data import ensure_seed_data
from app.storage import load_dict, load_json

app = FastAPI(title="Bimbelku Backend", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Seed the demo data so the UI has immediate content
ensure_seed_data()


class AttendancePayload(BaseModel):
    student_id: str = Field(..., example="std-001")
    student_name: str = Field(..., example="Budi")
    guardian_phone: str = Field(..., example="62812xxxx")
    branch: str = Field(..., example="Cabang A")
    class_name: str = Field(..., example="Matematika")
    status: str = Field(..., example="Hadir")
    session_time: datetime = Field(..., example="2024-05-18T14:00:00")


class InvoicePayload(BaseModel):
    invoice_number: str = Field(..., example="inv-2024-05-001")
    student_id: str = Field(..., example="std-001")
    student_name: str = Field(..., example="Budi")
    guardian_phone: str = Field(..., example="62812xxxx")
    branch: str = Field(..., example="Cabang A")
    amount: float = Field(..., gt=0, example=350000)
    due_date: datetime = Field(..., example="2024-05-25T23:59:00")
    payment_link: str | None = Field(None, example="https://contoh-pembayaran.com/pay/inv-2024-05-001")


class RegistrationPayload(BaseModel):
    student_id: str = Field(..., example="std-001")
    student_name: str = Field(..., example="Budi")
    guardian_phone: str = Field(..., example="62812xxxx")
    branch: str = Field(..., example="Cabang A")

    @validator("guardian_phone")
    def ensure_phone(cls, value: str) -> str:
        if not value.startswith("62"):
            raise ValueError("Gunakan format internasional yang dimulai dengan 62")
        return value


class OneSenderConfigPayload(BaseModel):
    api_url: str | None = Field(None, example="https://wa5720.oneapi.my.id/api/v1/messages")
    token: str | None = Field(None, alias="api_key", example="your-api-key")
    device_id: str | None = Field(None, example="device-123")
    sender_phone: str | None = Field(None, example="6282324523918")
    phone_number: str | None = Field(None, example="6282324523918")

    class Config:
        allow_population_by_field_name = True


class BulkAttendancePayload(BaseModel):
    student_ids: list[str] = Field(..., example=["STD-001", "STD-002"])
    status: str = Field("Hadir", example="Hadir")
    class_name: str = Field("Reguler", example="Matematika Reguler")
    session_time: datetime | None = Field(None, example="2024-05-18T14:00:00")


class InvoiceReminderPayload(BaseModel):
    invoice_number: str = Field(..., example="INV-001")


@app.get("/api/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/attendance")
def create_attendance(payload: AttendancePayload) -> dict[str, Any]:
    try:
        return record_attendance(**payload.dict())
    except requests.RequestException as exc:  # pragma: no cover - network
        raise HTTPException(status_code=502, detail=str(exc))


@app.post("/api/attendance/bulk")
def bulk_attendance(payload: BulkAttendancePayload) -> dict[str, Any]:
    try:
        return record_bulk_attendance(**payload.dict())
    except requests.RequestException as exc:  # pragma: no cover - network
        raise HTTPException(status_code=502, detail=str(exc))


@app.post("/api/invoices")
def create_invoice_api(payload: InvoicePayload) -> dict[str, Any]:
    try:
        return create_invoice(**payload.dict())
    except requests.RequestException as exc:  # pragma: no cover - network
        raise HTTPException(status_code=502, detail=str(exc))


@app.post("/api/invoices/remind")
def remind_invoice(payload: InvoiceReminderPayload) -> dict[str, Any]:
    try:
        return send_invoice_reminder(payload.invoice_number)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except requests.RequestException as exc:  # pragma: no cover - network
        raise HTTPException(status_code=502, detail=str(exc))


@app.post("/api/registrations")
def create_registration(payload: RegistrationPayload) -> dict[str, Any]:
    return register_student(**payload.dict())


@app.get("/api/students")
def list_students_api() -> list[dict[str, Any]]:
    return list_students()


@app.get("/api/summary")
def summary() -> dict[str, list[dict[str, Any]]]:
    return {
        "attendance": load_json(storage_settings.attendance_path()),
        "invoices": load_json(storage_settings.invoices_path()),
        "registrations": list_students(),
        "notification_logs": load_json(storage_settings.logs_path()),
    }


@app.get("/api/invoices/outstanding")
def outstanding_invoices() -> list[dict[str, Any]]:
    return list_outstanding_invoices()


@app.get("/api/onesender-config")
def get_onesender_config() -> dict[str, Any]:
    persisted = load_dict(storage_settings.onesender_settings_path())
    effective = current_settings()
    return {
        "source": "file" if persisted else "env",
        "api_url": effective.api_url,
        "device_id": effective.device_id,
        "sender_phone": effective.sender_phone,
        "token": effective.token,
    }


@app.post("/api/onesender-config")
def update_onesender_config(payload: OneSenderConfigPayload) -> dict[str, Any]:
    if not any([payload.api_url, payload.token, payload.device_id, payload.sender_phone, payload.phone_number]):
        raise HTTPException(status_code=400, detail="Isi minimal satu field konfigurasi Onesender")

    existing = load_dict(storage_settings.onesender_settings_path())
    data = existing.copy()
    if payload.api_url:
        data["api_url"] = payload.api_url
    if payload.token:
        data["token"] = payload.token
    phone = payload.sender_phone or payload.phone_number
    if phone:
        data["sender_phone"] = phone
    if payload.device_id:
        data["device_id"] = payload.device_id

    persist_settings(data)
    effective = current_settings()
    return {"message": "Konfigurasi Onesender disimpan", "data": data, "effective": {
        "api_url": effective.api_url,
        "device_id": effective.device_id,
        "sender_phone": effective.sender_phone,
    }}


app.mount("/", StaticFiles(directory="static", html=True), name="static")


@app.get("/")
def index() -> FileResponse:
    return FileResponse("static/index.html")


if __name__ == "__main__":
    import argparse
    import uvicorn

    parser = argparse.ArgumentParser(description="Run Bimbelku FastAPI app")
    parser.add_argument("--host", default="0.0.0.0", help="Bind host (default: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=8000, help="Bind port (default: 8000)")
    parser.add_argument("--reload", action="store_true", help="Enable autoreload (development only)")
    args = parser.parse_args()

    uvicorn.run(app, host=args.host, port=args.port, reload=args.reload)
