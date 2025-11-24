from __future__ import annotations

from datetime import date

from PySide6.QtCore import Qt, QTimer, QUrl
from PySide6.QtMultimedia import QSoundEffect
from PySide6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget
from PySide6.QtGui import QGuiApplication

from models.customer import CustomerRecord
from services.reminder import ReminderService
from utils.settings import settings


class ReminderPopup(QWidget):
    def __init__(
        self,
        record: CustomerRecord,
        reminder_service: ReminderService,
        on_completed,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setWindowFlags(Qt.Window | Qt.WindowStaysOnTopHint)
        self.record = record
        self.reminder_service = reminder_service
        self.on_completed = on_completed
        self.setWindowTitle("Yenileme Hatırlatması")
        self.setStyleSheet("background-color: white; padding: 20px;")
        layout = QVBoxLayout(self)
        days_left = (record.renewal_date - date.today()).days
        layout.addWidget(QLabel(f"{record.name} - {record.service_name}"))
        layout.addWidget(QLabel(f"Yenileme tarihi: {record.renewal_date.isoformat()} (Kalan {days_left} gün)"))

        snooze_btn = QPushButton("Snooze (15 dk)")
        snooze_btn.clicked.connect(self.handle_snooze)
        done_btn = QPushButton("Tamamlandı")
        done_btn.clicked.connect(self.handle_done)
        layout.addWidget(snooze_btn)
        layout.addWidget(done_btn)

        self.sound = None
        if settings.reminder_sound and settings.reminder_sound.exists():
            self.sound = QSoundEffect()
            self.sound.setSource(QUrl.fromLocalFile(str(settings.reminder_sound)))
            self.sound.setLoopCount(1)
            self.sound.play()

        self._auto_focus()

    def _auto_focus(self) -> None:
        screen = QGuiApplication.primaryScreen()
        if screen:
            geo = screen.availableGeometry()
            self.move(geo.center() - self.rect().center())
        QTimer.singleShot(100, self.raise_)

    def handle_snooze(self) -> None:
        self.reminder_service.snooze(self.record.id)
        self.close()

    def handle_done(self) -> None:
        self.reminder_service.clear(self.record.id)
        self.on_completed(self.record)
        self.close()

