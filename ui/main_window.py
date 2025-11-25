from __future__ import annotations

from PySide6.QtCore import QTimer, Qt, QSize
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
    QComboBox,
    QLabel,
    QFrame,
    QDialog
)
from PySide6.QtGui import QIcon, QFont

from models.customer import ActivityLogEntry, CustomerRecord
from services.logger import LoggingService
from services.reminder import ReminderService
from services.storage import StorageService
from ui.components import ActivityLogTable, CustomerListWidget, DashboardWidget
from ui.details import CustomerDetailsDialog
from ui.forms import CustomerFormDialog, STATUS_CHOICES
from ui.reminder_popup import ReminderPopup
from ui.theme import STYLESHEET

class SidebarButton(QPushButton):
    def __init__(self, text, icon_name=None, parent=None):
        super().__init__(text, parent)
        self.setObjectName("sidebar_btn")
        self.setCheckable(True)
        self.setAutoExclusive(True)
        self.setCursor(Qt.PointingHandCursor)
        # If we had icons, we would set them here
        # self.setIcon(QIcon(icon_name)) 

class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("WT-MTS - Web Tasarım Müşteri Takip Sistemi")
        self.resize(1280, 800)
        self.setStyleSheet(STYLESHEET)

        self.logger = LoggingService()
        self.reminder_service = ReminderService()
        self.storage = StorageService(logger=self.logger)
        self.records: list[CustomerRecord] = self.storage.load_customers()
        self.filtered_records = list(self.records)

        # Main Container
        container = QWidget()
        self.setCentralWidget(container)
        main_layout = QHBoxLayout(container)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = self._build_sidebar()
        main_layout.addWidget(self.sidebar)

        # Right Content Area
        right_content = QWidget()
        right_content.setObjectName("content_area")
        right_layout = QVBoxLayout(right_content)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # Top Bar
        self.top_bar = self._build_top_bar()
        right_layout.addWidget(self.top_bar)

        # Stacked Pages
        self.pages = QStackedWidget()
        
        # Page 1: Dashboard
        self.dashboard_tab = DashboardWidget()
        self.pages.addWidget(self.dashboard_tab)

        # Page 2: Customers
        self.customers_tab = self._build_customers_tab()
        self.pages.addWidget(self.customers_tab)

        # Page 3: Logs
        self.logs_tab = self._build_logs_tab()
        self.pages.addWidget(self.logs_tab)

        right_layout.addWidget(self.pages)
        main_layout.addWidget(right_content)

        # Initial State
        self.refresh_dashboard()
        self.refresh_logs()
        self.nav_dashboard.setChecked(True)
        self.switch_page(0, "Dashboard")

        # Timer
        # self.reminder_timer = QTimer(self)
        # self.reminder_timer.setInterval(60_000)
        # self.reminder_timer.timeout.connect(self.run_reminder_cycle)
        # self.reminder_timer.start()
        # QTimer.singleShot(2000, self.run_reminder_cycle)

    def _build_sidebar(self) -> QWidget:
        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(250)
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # App Logo / Title Area
        logo_area = QLabel("WT-MTS")
        logo_area.setAlignment(Qt.AlignCenter)
        logo_area.setStyleSheet("font-size: 24px; font-weight: bold; padding: 20px; color: white;")
        layout.addWidget(logo_area)

        # Navigation Buttons
        self.nav_dashboard = SidebarButton("Dashboard")
        self.nav_dashboard.clicked.connect(lambda: self.switch_page(0, "Dashboard"))
        layout.addWidget(self.nav_dashboard)

        self.nav_customers = SidebarButton("Müşteriler")
        self.nav_customers.clicked.connect(lambda: self.switch_page(1, "Müşteriler"))
        layout.addWidget(self.nav_customers)

        self.nav_logs = SidebarButton("Loglar")
        self.nav_logs.clicked.connect(lambda: self.switch_page(2, "Loglar"))
        layout.addWidget(self.nav_logs)

        layout.addStretch()
        
        # Footer area in sidebar
        version_label = QLabel("v1.0.0")
        version_label.setStyleSheet("color: #bdc3c7; padding: 10px; text-align: center;")
        version_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(version_label)

        return sidebar

    def _build_top_bar(self) -> QWidget:
        top_bar = QWidget()
        top_bar.setObjectName("top_bar")
        top_bar.setFixedHeight(60)
        layout = QHBoxLayout(top_bar)
        layout.setContentsMargins(20, 0, 20, 0)
        
        self.page_title_label = QLabel("Dashboard")
        self.page_title_label.setObjectName("page_title")
        layout.addWidget(self.page_title_label)
        
        layout.addStretch()
        
        # User Profile / Settings placeholders
        user_label = QLabel("Admin User")
        user_label.setStyleSheet("font-weight: bold; color: #34495e;")
        layout.addWidget(user_label)
        
        return top_bar

    def switch_page(self, index: int, title: str):
        self.pages.setCurrentIndex(index)
        self.page_title_label.setText(title)

    def _build_customers_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Filter Area
        filter_frame = QFrame()
        filter_frame.setStyleSheet("background-color: white; border-radius: 4px; border: 1px solid #dee2e6;")
        filter_layout = QHBoxLayout(filter_frame)
        filter_layout.setContentsMargins(15, 15, 15, 15)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Ara...")
        self.search_input.textChanged.connect(self.apply_filters)
        
        self.status_filter = QComboBox()
        self.status_filter.addItem("Tümü")
        self.status_filter.addItems(STATUS_CHOICES)
        self.status_filter.currentIndexChanged.connect(self.apply_filters)
        
        filter_layout.addWidget(QLabel("Filtre:"))
        filter_layout.addWidget(self.search_input, stretch=2)
        filter_layout.addWidget(QLabel("Durum:"))
        filter_layout.addWidget(self.status_filter)
        
        layout.addWidget(filter_frame)

        # Toolbar
        toolbar_layout = QHBoxLayout()
        add_btn = QPushButton("+ Yeni Müşteri")
        add_btn.setObjectName("primary_btn")
        add_btn.clicked.connect(self.create_customer)
        
        details_btn = QPushButton("Detaylar & Finans")
        details_btn.setObjectName("info_btn") # Assuming we have or can add this style, or just use default
        details_btn.clicked.connect(self.show_customer_details)

        edit_btn = QPushButton("Düzenle")
        edit_btn.setObjectName("secondary_btn")
        edit_btn.clicked.connect(self.edit_customer)
        
        delete_btn = QPushButton("Sil")
        delete_btn.setObjectName("danger_btn")
        delete_btn.clicked.connect(self.delete_customer)
        
        toolbar_layout.addWidget(add_btn)
        toolbar_layout.addWidget(details_btn)
        toolbar_layout.addWidget(edit_btn)
        toolbar_layout.addWidget(delete_btn)
        toolbar_layout.addStretch()
        
        layout.addLayout(toolbar_layout)

        # Table (Now List)
        self.customers_table = CustomerListWidget()
        self.customers_table.doubleClicked.connect(lambda _: self.show_customer_details())
        layout.addWidget(self.customers_table)

        self.refresh_table()
        return tab

    def _build_logs_tab(self) -> QWidget:
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(20, 20, 20, 20)
        
        self.logs_table = ActivityLogTable()
        layout.addWidget(self.logs_table)
        
        refresh_btn = QPushButton("Son 30 Günü Yenile")
        refresh_btn.clicked.connect(self.refresh_logs)
        layout.addWidget(refresh_btn, alignment=Qt.AlignRight)
        
        return tab

    def load_records(self) -> None:
        self.records = self.storage.load_customers()
        self.filtered_records = list(self.records)

    def refresh_table(self) -> None:
        self.customers_table.load_records(self.filtered_records)

    def refresh_dashboard(self) -> None:
        logs = self.logger.list_last_days(30)
        self.dashboard_tab.update_metrics(self.records, self.reminder_service, logs)

    def refresh_logs(self) -> None:
        entries = self.logger.list_last_days()
        self.logs_table.load_logs(entries)

    def apply_filters(self) -> None:
        search_term = self.search_input.text().lower()
        status_filter = self.status_filter.currentText()
        results = []
        for record in self.records:
            matches_status = status_filter == "Tümü" or record.status == status_filter
            matches_term = search_term in record.name.lower() or search_term in record.service_name.lower()
            if matches_status and matches_term:
                results.append(record)
        self.filtered_records = results
        self.refresh_table()
        self.refresh_dashboard()

    # CRUD handlers
    def create_customer(self) -> None:
        dialog = CustomerFormDialog(self)
        if dialog.exec() == QDialog.Accepted:
            record = dialog.build_record()
            try:
                self.storage.add_customer(record)
            except ValueError as exc:
                QMessageBox.critical(self, "Hata", str(exc))
            self.load_records()
            self.apply_filters()

    def _get_selected_record(self) -> CustomerRecord | None:
        record_id = self.customers_table.get_selected_record_id()
        if not record_id:
            return None
        for record in self.records:
            if record.id == record_id:
                return record
        return None

    def edit_customer(self) -> None:
        record = self._get_selected_record()
        if not record:
            QMessageBox.information(self, "Bilgi", "Lütfen bir kayıt seçin.")
            return
        dialog = CustomerFormDialog(self, record=record)
        if dialog.exec() == QDialog.Accepted:
            updated = dialog.build_record()
            updated_fields = vars(updated).copy()
            updated_fields.pop("id", None)
            try:
                self.storage.update_customer(record.id, updated_fields)
            except ValueError as exc:
                QMessageBox.critical(self, "Hata", str(exc))
            self.load_records()
            self.apply_filters()

    def delete_customer(self) -> None:
        record = self._get_selected_record()
        if not record:
            QMessageBox.information(self, "Bilgi", "Lütfen bir kayıt seçin.")
            return
        confirm = QMessageBox.question(
            self,
            "Onay",
            f"{record.name} kaydı silinsin mi?",
            QMessageBox.Yes | QMessageBox.No,
        )
        if confirm == QMessageBox.Yes:
            try:
                self.storage.delete_customer(record.id)
            except ValueError as exc:
                QMessageBox.critical(self, "Hata", str(exc))
            self.load_records()
            self.apply_filters()

    def show_customer_details(self) -> None:
        record = self._get_selected_record()
        if not record:
            QMessageBox.information(self, "Bilgi", "Lütfen bir kayıt seçin.")
            return
        
        # We pass the storage service so the dialog can save transactions
        dialog = CustomerDetailsDialog(self, record, self.storage)
        dialog.exec()
        
        # Refresh table in case something changed (e.g. total fee edited via details -> edit)
        self.load_records()
        self.apply_filters()

    # Reminder cycle
    def run_reminder_cycle(self) -> None:
        self.load_records()
        upcoming = self.reminder_service.scan(self.records)
        for record in upcoming:
            popup = ReminderPopup(record, self.reminder_service, self._log_reminder_ack)
            popup.show()

    def _log_reminder_ack(self, record: CustomerRecord) -> None:
        entry = ActivityLogEntry(
            action="REMINDER_ACK",
            record_id=record.id,
            record_name=record.name,
            details="Hatırlatma onaylandı",
        )
        self.logger.append(entry)
        self.refresh_logs()
