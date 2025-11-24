from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QHeaderView,
    QFrame,
    QGridLayout
)

from models.customer import ActivityLogEntry, CustomerRecord
from services.reminder import ReminderService


class CustomersTableWidget(QTableWidget):
    headers = [
        "Müşteri",
        "Telefon",
        "E-posta",
        "Hizmet",
        "Kaynak",
        "Başlangıç",
        "Yenileme",
        "Durum",
    ]

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setColumnCount(len(self.headers))
        self.setHorizontalHeaderLabels(self.headers)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        self.setAlternatingRowColors(True)
        self.verticalHeader().setVisible(False)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.setShowGrid(False)

    def load_records(self, records: list[CustomerRecord]) -> None:
        self.setRowCount(len(records))
        for row, record in enumerate(records):
            values = [
                record.name,
                record.phone,
                record.email,
                record.service_name,
                record.service_source,
                record.start_date.isoformat(),
                record.renewal_date.isoformat(),
                record.status,
            ]
            for col, value in enumerate(values):
                item = QTableWidgetItem(value)
                self.setItem(row, col, item)

    def selected_record_id(self, records: list[CustomerRecord]) -> str | None:
        selected = self.currentRow()
        if selected < 0 or selected >= len(records):
            return None
        return records[selected].id


class ActivityLogTable(QTableWidget):
    headers = ["Tarih", "İşlem", "Kayıt", "Detay"]

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setColumnCount(len(self.headers))
        self.setHorizontalHeaderLabels(self.headers)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        self.verticalHeader().setVisible(False)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.setShowGrid(False)
        self.setAlternatingRowColors(True)

    def load_logs(self, entries: list[ActivityLogEntry]) -> None:
        self.setRowCount(len(entries))
        for row, entry in enumerate(entries):
            values = [
                entry.timestamp.strftime("%Y-%m-%d %H:%M"),
                entry.action,
                entry.record_name,
                entry.details or "",
            ]
            for col, value in enumerate(values):
                item = QTableWidgetItem(value)
                self.setItem(row, col, item)


class StatCard(QFrame):
    def __init__(self, title: str, value: str, color: str = "#0d6efd", parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: white;
                border-radius: 8px;
                border: 1px solid #e0e0e0;
            }}
            QLabel#title {{
                color: #7f8c8d;
                font-size: 13px;
                font-weight: 600;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }}
            QLabel#value {{
                color: {color};
                font-size: 28px;
                font-weight: 700;
                margin-top: 5px;
            }}
        """)
        layout = QVBoxLayout(self)
        
        title_lbl = QLabel(title)
        title_lbl.setObjectName("title")
        layout.addWidget(title_lbl)
        
        self.value_lbl = QLabel(value)
        self.value_lbl.setObjectName("value")
        layout.addWidget(self.value_lbl)

    def set_value(self, value: str):
        self.value_lbl.setText(value)


class DashboardWidget(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Cards Grid
        grid = QGridLayout()
        grid.setSpacing(20)
        
        self.total_card = StatCard("Toplam Müşteri", "0", "#3498db")
        grid.addWidget(self.total_card, 0, 0)
        
        self.upcoming_card = StatCard("Yaklaşan Yenileme", "0", "#e74c3c")
        grid.addWidget(self.upcoming_card, 0, 1)
        
        self.active_card = StatCard("Aktif Müşteriler", "0", "#2ecc71")
        grid.addWidget(self.active_card, 0, 2)
        
        layout.addLayout(grid)
        
        # Recent Activity Section
        layout.addSpacing(30)
        recent_label = QLabel("Son Aktiviteler")
        recent_label.setStyleSheet("font-size: 18px; font-weight: 600; color: #34495e; margin-bottom: 10px;")
        layout.addWidget(recent_label)
        
        self.recent_logs_table = ActivityLogTable()
        self.recent_logs_table.setFixedHeight(300)  # Limit height
        layout.addWidget(self.recent_logs_table)
        
        layout.addStretch()

    def update_metrics(self, records: list[CustomerRecord], reminder: ReminderService, logs: list[ActivityLogEntry] = None) -> None:
        total = len(records)
        upcoming = len([record for record in records if reminder.within_threshold(record)])
        active = len([r for r in records if r.status == "Aktif"])
        
        self.total_card.set_value(str(total))
        self.upcoming_card.set_value(str(upcoming))
        self.active_card.set_value(str(active))
        
        if logs:
            # Show last 5 logs
            recent_logs = logs[-5:]
            recent_logs.reverse() # Show newest first
            self.recent_logs_table.load_logs(recent_logs)
