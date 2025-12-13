"""Configuration helpers for the Onesender integration and demo data paths."""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class OneSenderSettings:
    """Settings required to talk to the Onesender API.

    Some Onesender dashboards label the sender as a *phone number* instead of a
    Device ID. To keep the payload compatible, you can set either
    ``ONESENDER_DEVICE_ID`` **or** ``ONESENDER_PHONE_NUMBER`` (or
    ``ONESENDER_SENDER_PHONE``); the phone value will be used as the
    ``device_id`` when a dedicated Device ID is not available.
    """

    # Default to full API base; append /messages in the client.
    api_url: str = os.getenv("ONESENDER_API_URL", "https://wa5720.oneapi.my.id/api/v1")
    token: str = os.getenv("ONESENDER_TOKEN", "your-token")
    device_id: str = os.getenv("ONESENDER_DEVICE_ID", "")
    sender_phone: str | None = os.getenv("ONESENDER_PHONE_NUMBER") or os.getenv("ONESENDER_SENDER_PHONE")

    def __post_init__(self) -> None:
        # Fall back to sender phone when dashboard does not expose a distinct device ID.
        if not self.device_id:
            self.device_id = self.sender_phone or "your-device-id"

    def headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"}


@dataclass
class StorageSettings:
    """Paths for simple JSON storage used in the demo implementation."""

    base_dir: str = os.getenv("BIMBELKU_DATA_DIR", ".data")

    def attendance_path(self) -> str:
        return os.path.join(self.base_dir, "attendance.json")

    def invoices_path(self) -> str:
        return os.path.join(self.base_dir, "invoices.json")

    def logs_path(self) -> str:
        return os.path.join(self.base_dir, "notification_logs.json")

    def registrations_path(self) -> str:
        return os.path.join(self.base_dir, "registrations.json")

    def onesender_settings_path(self) -> str:
        return os.path.join(self.base_dir, "onesender_settings.json")


onesender_settings = OneSenderSettings()
storage_settings = StorageSettings()
