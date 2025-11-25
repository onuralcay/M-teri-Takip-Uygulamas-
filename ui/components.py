from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QHeaderView,
    QFrame,
    QGridLayout,
    QScrollArea,
    QGraphicsDropShadowEffect,
    QSizePolicy,
)
from PySide6.QtGui import QColor

from models.customer import ActivityLogEntry, CustomerRecord
from services.reminder import ReminderService


class CustomersTableWidget(QTableWidget):
    headers = [
        "Müşteri",
        "Telefon",
        "E-posta",
        "Hizmet",
        "Web Adresi",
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


class CustomerCard(QFrame):
    def __init__(self, record: CustomerRecord, parent=None):
        super().__init__(parent)
        self.record = record
        self.setCursor(Qt.PointingHandCursor)
        self.setObjectName("customer_card")
        
        # Style
        self.setStyleSheet("""
            QFrame#customer_card {
                background-color: white;
                border-radius: 10px;
                border: 1px solid #e0e0e0;
            }
            QFrame#customer_card:hover {
                border: 1px solid #3498db;
            }
        """)
        
        # Shadow
        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(15)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 20))
        self.setGraphicsEffect(shadow)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(20)
        
        # 1. Info Section (Name, Phone, Email)
        info_layout = QVBoxLayout()
        name_lbl = QLabel(record.name)
        name_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50;")
        
        contact_lbl = QLabel(f"{record.phone} • {record.email}")
        contact_lbl.setStyleSheet("color: #7f8c8d; font-size: 13px;")
        
        info_layout.addWidget(name_lbl)
        info_layout.addWidget(contact_lbl)
        layout.addLayout(info_layout, stretch=3)
        
        # 2. Service Section
        service_layout = QVBoxLayout()
        service_lbl = QLabel(record.service_name)
        service_lbl.setStyleSheet("font-weight: 600; color: #34495e;")
        
        source_lbl = QLabel(record.service_source)
        source_lbl.setStyleSheet("color: #7f8c8d; font-size: 12px;")
        
        service_layout.addWidget(service_lbl)
        service_layout.addWidget(source_lbl)
        layout.addLayout(service_layout, stretch=2)
        
        # 3. Dates Section
        date_layout = QVBoxLayout()
        start_lbl = QLabel(f"Başlangıç: {record.start_date.strftime('%d.%m.%Y')}")
        renew_lbl = QLabel(f"Yenileme: {record.renewal_date.strftime('%d.%m.%Y')}")
        for lbl in (start_lbl, renew_lbl):
            lbl.setStyleSheet("color: #7f8c8d; font-size: 12px;")
            date_layout.addWidget(lbl)
        layout.addLayout(date_layout, stretch=2)
        
        # 4. Status & Balance Section
        status_layout = QVBoxLayout()
        status_lbl = QLabel(record.status)
        status_color = "#2ecc71" if record.status == "Aktif" else "#95a5a6"
        if record.status == "Beklemede": status_color = "#f1c40f"
        if record.status == "İptal Edildi": status_color = "#e74c3c"
        
        status_lbl.setStyleSheet(f"""
            background-color: {status_color};
            color: white;
            padding: 5px 10px;
            border-radius: 12px;
            font-weight: bold;
            font-size: 12px;
        """)
        status_lbl.setAlignment(Qt.AlignCenter)
        status_lbl.setFixedWidth(100)
        
        # Balance Label
        balance = record.remaining_balance
        balance_text = f"{balance:,.0f} TL"
        balance_color = "#e74c3c" if balance > 0 else "#27ae60" # Red if debt, Green if paid
        balance_lbl = QLabel(balance_text)
        balance_lbl.setStyleSheet(f"color: {balance_color}; font-weight: bold; font-size: 13px; margin-top: 5px;")
        balance_lbl.setAlignment(Qt.AlignCenter)
        
        status_layout.addWidget(status_lbl)
        status_layout.addWidget(balance_lbl)
        layout.addLayout(status_layout)

    def set_selected(self, selected: bool):
        if selected:
            self.setStyleSheet("""
                QFrame#customer_card {
                    background-color: #f0f8ff;
                    border-radius: 10px;
                    border: 2px solid #3498db;
                }
            """)
        else:
            self.setStyleSheet("""
                QFrame#customer_card {
                    background-color: white;
                    border-radius: 10px;
                    border: 1px solid #e0e0e0;
                }
                QFrame#customer_card:hover {
                    border: 1px solid #3498db;
                }
            """)


class CustomerListWidget(QScrollArea):
    doubleClicked = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        self.container = QWidget()
        self.container.setStyleSheet("background-color: transparent;")
        self.layout = QVBoxLayout(self.container)
        self.layout.setSpacing(15)
        self.layout.setContentsMargins(5, 5, 5, 5)
        self.layout.addStretch()
        
        self.setWidget(self.container)
        self.cards = []
        self.selected_id = None

    def load_records(self, records: list[CustomerRecord]) -> None:
        # Clear existing
        while self.layout.count():
            item = self.layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        self.cards = []
        self.selected_id = None
        
        # Add new cards
        for record in records:
            card = CustomerCard(record)
            card.mousePressEvent = lambda e, r=record, c=card: self.handle_click(r, c)
            card.mouseDoubleClickEvent = lambda e, r=record: self.handle_double_click(r)
            self.layout.insertWidget(len(self.cards), card)
            self.cards.append(card)

    def handle_click(self, record, card):
        self.selected_id = record.id
        for c in self.cards:
            c.set_selected(c == card)

    def handle_double_click(self, record):
        self.doubleClicked.emit(record.id)

    def get_selected_record_id(self) -> str | None:
        return self.selected_id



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
