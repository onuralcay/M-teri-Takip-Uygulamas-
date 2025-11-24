from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Literal
import uuid


StatusType = Literal["Aktif", "Tamamlandı", "Beklemede", "İptal Edildi"]


def _generate_id() -> str:
    return uuid.uuid4().hex


@dataclass
class CustomerRecord:
    name: str
    phone: str
    email: str
    service_name: str
    service_source: str
    start_date: date
    renewal_date: date
    notes: str | None
    status: StatusType
    id: str = field(default_factory=_generate_id)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "phone": self.phone,
            "email": self.email,
            "service_name": self.service_name,
            "service_source": self.service_source,
            "start_date": self.start_date.isoformat(),
            "renewal_date": self.renewal_date.isoformat(),
            "notes": self.notes,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CustomerRecord":
        return cls(
            id=data["id"],
            name=data["name"],
            phone=data["phone"],
            email=data["email"],
            service_name=data["service_name"],
            service_source=data["service_source"],
            start_date=date.fromisoformat(data["start_date"]),
            renewal_date=date.fromisoformat(data["renewal_date"]),
            notes=data.get("notes"),
            status=data["status"],
        )


@dataclass
class ActivityLogEntry:
    action: Literal["CREATE", "UPDATE", "DELETE", "STATUS_CHANGE", "REMINDER_ACK"]
    record_id: str
    record_name: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    user: str = "default_user"
    details: str | None = None

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp.isoformat(),
            "action": self.action,
            "record_id": self.record_id,
            "record_name": self.record_name,
            "user": self.user,
            "details": self.details,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "ActivityLogEntry":
        return cls(
            timestamp=datetime.fromisoformat(data["timestamp"]),
            action=data["action"],
            record_id=data["record_id"],
            record_name=data["record_name"],
            user=data.get("user", "default_user"),
            details=data.get("details"),
        )


