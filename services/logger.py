from __future__ import annotations

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterable

from models.customer import ActivityLogEntry
from utils.settings import settings


class LoggingService:
    def __init__(self, log_file: Path | None = None) -> None:
        self.log_file = log_file or settings.log_file
        self.log_file.parent.mkdir(exist_ok=True)
        if not self.log_file.exists():
            self._write_entries([])

    def append(self, entry: ActivityLogEntry) -> None:
        entries = self.list_all()
        entries.append(entry)
        self._write_entries([item.to_dict() for item in entries])

    def list_all(self) -> list[ActivityLogEntry]:
        with self.log_file.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        return [ActivityLogEntry.from_dict(item) for item in data]

    def list_between(self, start: datetime, end: datetime) -> list[ActivityLogEntry]:
        return [entry for entry in self.list_all() if start <= entry.timestamp <= end]

    def list_last_days(self, days: int = 30) -> list[ActivityLogEntry]:
        end = datetime.utcnow()
        start = end - timedelta(days=days)
        return self.list_between(start, end)

    def _write_entries(self, data: Iterable[dict]) -> None:
        with self.log_file.open("w", encoding="utf-8") as fh:
            json.dump(list(data), fh, indent=2, ensure_ascii=False)


