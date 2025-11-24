from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QTextEdit,
)

from models.customer import CustomerRecord, StatusType


STATUS_CHOICES: tuple[StatusType, ...] = ("Aktif", "Tamamlandı", "Beklemede", "İptal Edildi")
SERVICE_CHOICES = [
    "Kurumsal Web Sitesi",
    "E-Ticaret",
    "SEO",
    "Bakım Anlaşması",
]
SOURCE_CHOICES = ["Tavsiye", "Instagram", "Google Ads", "Soğuk Arama"]


class CustomerFormDialog(QDialog):
    def __init__(self, parent=None, record: CustomerRecord | None = None) -> None:
        super().__init__(parent)
        self.record = record
        self.setWindowTitle("Müşteri Kaydı")

        layout = QFormLayout(self)
        self.name_input = QLineEdit()
        self.phone_input = QLineEdit()
        self.email_input = QLineEdit()
        self.service_input = QComboBox()
        self.service_input.addItems(SERVICE_CHOICES)
        self.source_input = QComboBox()
        self.source_input.addItems(SOURCE_CHOICES)
        self.start_date_input = QDateEdit()
        self.start_date_input.setCalendarPopup(True)
        self.renewal_date_input = QDateEdit()
        self.renewal_date_input.setCalendarPopup(True)
        self.notes_input = QTextEdit()
        self.status_input = QComboBox()
        self.status_input.addItems(STATUS_CHOICES)

        layout.addRow("Müşteri Adı", self.name_input)
        layout.addRow("Telefon", self.phone_input)
        layout.addRow("E-posta", self.email_input)
        layout.addRow("Hizmet", self.service_input)
        layout.addRow("Kaynak", self.source_input)
        layout.addRow("Başlangıç", self.start_date_input)
        layout.addRow("Yenileme", self.renewal_date_input)
        layout.addRow("Durum", self.status_input)
        layout.addRow("Notlar", self.notes_input)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        if record:
            self._populate(record)
        else:
            today = QDate.currentDate()
            self.start_date_input.setDate(today)
            self.renewal_date_input.setDate(today.addDays(180))

    def _populate(self, record: CustomerRecord) -> None:
        self.name_input.setText(record.name)
        self.phone_input.setText(record.phone)
        self.email_input.setText(record.email)
        self.service_input.setCurrentText(record.service_name)
        self.source_input.setCurrentText(record.service_source)
        self.start_date_input.setDate(QDate(record.start_date.year, record.start_date.month, record.start_date.day))
        self.renewal_date_input.setDate(
            QDate(record.renewal_date.year, record.renewal_date.month, record.renewal_date.day)
        )
        if record.notes:
            self.notes_input.setText(record.notes)
        self.status_input.setCurrentText(record.status)

    def build_record(self) -> CustomerRecord:
        result = CustomerRecord(
            name=self.name_input.text(),
            phone=self.phone_input.text(),
            email=self.email_input.text(),
            service_name=self.service_input.currentText(),
            service_source=self.source_input.currentText(),
            start_date=self._to_date(self.start_date_input.date()),
            renewal_date=self._to_date(self.renewal_date_input.date()),
            notes=self.notes_input.toPlainText() or None,
            status=self.status_input.currentText(),  # type: ignore
        )
        if self.record:
            result.id = self.record.id
        return result

    @staticmethod
    def _to_date(value: QDate) -> date:
        return date(year=value.year(), month=value.month(), day=value.day())

