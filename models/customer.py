from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Literal
import uuid


StatusType = Literal["Aktif", "Tamamlandı", "Beklemede", "İptal Edildi"]


def _generate_id() -> str:
    return uuid.uuid4().hex


@dataclass
class FinancialTransaction:
    type: Literal["Gelir", "Gider"]
    amount: float
    date: date
    description: str

    def to_dict(self) -> dict:
        return {
            "type": self.type,
            "amount": self.amount,
            "date": self.date.isoformat(),
            "description": self.description,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "FinancialTransaction":
        return cls(
            type=data["type"],
            amount=float(data["amount"]),
            date=date.fromisoformat(data["date"]),
            description=data["description"],
        )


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
    total_service_fee: float = 0.0
    transactions: list[FinancialTransaction] = field(default_factory=list)
    id: str = field(default_factory=_generate_id)

    @property
    def total_received_payment(self) -> float:
        return sum(t.amount for t in self.transactions if t.type == "Gelir")

    @property
    def total_expense(self) -> float:
        return sum(t.amount for t in self.transactions if t.type == "Gider")

    @property
    def remaining_balance(self) -> float:
        return self.total_service_fee - self.total_received_payment

    @property
    def net_profit(self) -> float:
        return self.total_service_fee - self.total_expense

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
            "total_service_fee": self.total_service_fee,
            "transactions": [t.to_dict() for t in self.transactions],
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
            total_service_fee=data.get("total_service_fee", 0.0),
            transactions=[FinancialTransaction.from_dict(t) for t in data.get("transactions", [])],
        )


@dataclass
class ActivityLogEntry:
    action: Literal["CREATE", "UPDATE", "DELETE", "STATUS_CHANGE", "REMINDER_ACK", "TRANSACTION_ADD", "TRANSACTION_DELETE"]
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


