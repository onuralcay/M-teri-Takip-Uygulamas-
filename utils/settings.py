from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)


@dataclass(frozen=True)
class AppSettings:
    reminder_days_before: int = 15
    reminder_snooze_minutes: int = 15
    storage_file: Path = DATA_DIR / "customers.json"
    log_file: Path = DATA_DIR / "logs.json"
    reminder_sound: Path | None = None  # optional wav/mp3


settings = AppSettings()


