from __future__ import annotations

import sys
from datetime import date, timedelta

from PySide6.QtWidgets import QApplication

from models.customer import CustomerRecord
from services.logger import LoggingService
from services.storage import StorageService
from ui.main_window import MainWindow


def seed_data(storage: StorageService) -> None:
    if storage.load_customers():
        return
    today = date.today()
    samples = [
        CustomerRecord(
            name="Atlas Digital",
            phone="+90 532 000 01 01",
            email="iletisim@atlas.com",
            service_name="Kurumsal Web Sitesi",
            service_source="Tavsiye",
            start_date=today - timedelta(days=120),
            renewal_date=today + timedelta(days=10),
            notes="Özel tasarım isteği",
            status="Aktif",
        ),
        CustomerRecord(
            name="Nova Store",
            phone="+90 555 111 22 33",
            email="support@novastore.com",
            service_name="E-Ticaret",
            service_source="Google Ads",
            start_date=today - timedelta(days=240),
            renewal_date=today + timedelta(days=40),
            notes=None,
            status="Aktif",
        ),
        CustomerRecord(
            name="BlueSEO",
            phone="+90 533 444 55 66",
            email="info@blueseo.com",
            service_name="SEO",
            service_source="Instagram",
            start_date=today - timedelta(days=365),
            renewal_date=today + timedelta(days=5),
            notes="Aylık rapor gönderilecek",
            status="Beklemede",
        ),
    ]
    storage.save_customers(samples)


def main() -> None:
    app = QApplication(sys.argv)
    logger = LoggingService()
    storage = StorageService(logger=logger)
    seed_data(storage)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

