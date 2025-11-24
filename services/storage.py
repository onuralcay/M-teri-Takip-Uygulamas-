from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

from models.customer import ActivityLogEntry, CustomerRecord
from utils.settings import settings
from services.logger import LoggingService


class StorageService:
    def __init__(
        self,
        storage_file: Path | None = None,
        logger: LoggingService | None = None,
    ) -> None:
        self.storage_file = storage_file or settings.storage_file
        self.logger = logger or LoggingService()
        self.storage_file.parent.mkdir(exist_ok=True)
        if not self.storage_file.exists():
            self._write_records([])

    # CRUD operations
    def load_customers(self) -> list[CustomerRecord]:
        with self.storage_file.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        return [CustomerRecord.from_dict(item) for item in data]

    def save_customers(self, records: Iterable[CustomerRecord]) -> None:
        data = [record.to_dict() for record in records]
        self._write_records(data)

    def add_customer(self, record: CustomerRecord) -> None:
        customers = self.load_customers()
        customers.append(record)
        self.save_customers(customers)
        self.logger.append(ActivityLogEntry(action="CREATE", record_id=record.id, record_name=record.name))

    def update_customer(self, record_id: str, updated_fields: dict) -> None:
        customers = self.load_customers()
        updated = False
        target_name = ""
        for idx, record in enumerate(customers):
            if record.id == record_id:
                for key, value in updated_fields.items():
                    setattr(record, key, value)
                customers[idx] = record
                target_name = record.name
                updated = True
                break
        if not updated:
            raise ValueError(f"Record {record_id} not found")
        self.save_customers(customers)
        self.logger.append(ActivityLogEntry(action="UPDATE", record_id=record_id, record_name=target_name))

    def delete_customer(self, record_id: str) -> None:
        customers = self.load_customers()
        target_name = ""
        filtered = []
        for record in customers:
            if record.id == record_id:
                target_name = record.name
                continue
            filtered.append(record)
        if len(filtered) == len(customers):
            raise ValueError(f"Record {record_id} not found")
        self.save_customers(filtered)
        self.logger.append(
            ActivityLogEntry(action="DELETE", record_id=record_id, record_name=target_name or record_id)
        )

    def _write_records(self, data: list[dict]) -> None:
        with self.storage_file.open("w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)

