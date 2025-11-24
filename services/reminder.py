from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Dict, List

from models.customer import CustomerRecord
from utils.settings import settings


class ReminderService:
    def __init__(self) -> None:
        self.snoozed_until: Dict[str, datetime] = {}

    def within_threshold(self, record: CustomerRecord, today: date | None = None) -> bool:
        today = today or date.today()
        days_left = (record.renewal_date - today).days
        return 0 <= days_left <= settings.reminder_days_before

    def should_alert(self, record: CustomerRecord, now: datetime | None = None) -> bool:
        if not self.within_threshold(record, today=(now or datetime.utcnow()).date()):
            return False
        now = now or datetime.utcnow()
        snoozed_until = self.snoozed_until.get(record.id)
        if snoozed_until and snoozed_until > now:
            return False
        return True

    def snooze(self, record_id: str) -> None:
        self.snoozed_until[record_id] = datetime.utcnow() + timedelta(
            minutes=settings.reminder_snooze_minutes
        )

    def clear(self, record_id: str) -> None:
        self.snoozed_until.pop(record_id, None)

    def scan(self, records: List[CustomerRecord]) -> List[CustomerRecord]:
        return [record for record in records if self.should_alert(record)]


