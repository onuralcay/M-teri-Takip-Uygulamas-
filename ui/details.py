from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QMessageBox,
    QFrame,
    QGroupBox,
    QFormLayout,
)

from models.customer import CustomerRecord, FinancialTransaction, ActivityLogEntry
from services.storage import StorageService
from ui.forms import TransactionFormDialog, CustomerFormDialog


class CustomerDetailsDialog(QDialog):
    def __init__(self, parent=None, record: CustomerRecord = None, storage: StorageService = None) -> None:
        super().__init__(parent)
        self.record = record
        self.storage = storage
        self.setWindowTitle(f"Müşteri Detayı: {record.name}")
        self.resize(800, 700)

        self.layout = QVBoxLayout(self)
        
        # 1. Customer Info Section
        self.info_group = QGroupBox("Müşteri Bilgileri")
        self.info_layout = QFormLayout(self.info_group)
        self.info_layout.setLabelAlignment(Qt.AlignRight)
        
        # We'll use labels that we can update in refresh_ui if needed, 
        # but for now since edit_customer updates self.record and calls refresh_ui,
        # we should probably make these labels instance variables or rebuild them.
        # Let's make them instance variables to update them easily.
        
        self.lbl_name = QLabel()
        self.lbl_phone = QLabel()
        self.lbl_email = QLabel()
        self.lbl_service = QLabel()
        self.lbl_source = QLabel()
        self.lbl_dates = QLabel()
        self.lbl_status = QLabel()
        self.lbl_notes = QLabel()
        self.lbl_notes.setWordWrap(True)
        
        self.info_layout.addRow("<b>Ad Soyad:</b>", self.lbl_name)
        self.info_layout.addRow("<b>Telefon:</b>", self.lbl_phone)
        self.info_layout.addRow("<b>E-posta:</b>", self.lbl_email)
        self.info_layout.addRow("<b>Hizmet:</b>", self.lbl_service)
        self.info_layout.addRow("<b>Web Adresi:</b>", self.lbl_source)
        self.info_layout.addRow("<b>Tarihler:</b>", self.lbl_dates)
        self.info_layout.addRow("<b>Durum:</b>", self.lbl_status)
        self.info_layout.addRow("<b>Notlar:</b>", self.lbl_notes)
        
        self.layout.addWidget(self.info_group)

        # 2. Financial Summary Section
        self.summary_frame = QFrame()
        self.summary_frame.setStyleSheet("background-color: #f8f9fa; border-radius: 8px; padding: 10px;")
        self.summary_layout = QHBoxLayout(self.summary_frame)
        
        self.lbl_total_fee = QLabel()
        self.lbl_received = QLabel()
        self.lbl_expense = QLabel()
        self.lbl_balance = QLabel()
        
        for lbl in (self.lbl_total_fee, self.lbl_received, self.lbl_expense, self.lbl_balance):
            lbl.setStyleSheet("font-size: 14px; font-weight: bold;")
            self.summary_layout.addWidget(lbl)
            
        self.layout.addWidget(self.summary_frame)
        
        # Actions Toolbar
        self.toolbar = QHBoxLayout()
        
        self.btn_add_transaction = QPushButton("+ Finansal Hareket Ekle")
        self.btn_add_transaction.clicked.connect(self.add_transaction)
        
        self.btn_delete_transaction = QPushButton("Seçili Hareketi Sil")
        self.btn_delete_transaction.clicked.connect(self.delete_transaction)
        self.btn_delete_transaction.setStyleSheet("background-color: #e74c3c; color: white;")
        
        self.btn_edit_customer = QPushButton("Müşteri Bilgilerini Düzenle")
        self.btn_edit_customer.clicked.connect(self.edit_customer)
        
        self.toolbar.addWidget(self.btn_add_transaction)
        self.toolbar.addWidget(self.btn_delete_transaction)
        self.toolbar.addWidget(self.btn_edit_customer)
        self.toolbar.addStretch()
        
        self.layout.addLayout(self.toolbar)
        
        # Transactions Table
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Tarih", "Tür", "Miktar", "Açıklama"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.layout.addWidget(self.table)
        
        self.refresh_ui()

    def refresh_ui(self):
        # Update Info
        self.lbl_name.setText(self.record.name)
        self.lbl_phone.setText(self.record.phone)
        self.lbl_email.setText(self.record.email)
        self.lbl_service.setText(self.record.service_name)
        self.lbl_source.setText(self.record.service_source)
        self.lbl_dates.setText(f"Başlangıç: {self.record.start_date.strftime('%d.%m.%Y')} | Yenileme: {self.record.renewal_date.strftime('%d.%m.%Y')}")
        self.lbl_status.setText(self.record.status)
        self.lbl_notes.setText(self.record.notes or "-")
        
        # Update Summary
        self.lbl_total_fee.setText(f"Hizmet Bedeli: {self.record.total_service_fee:,.2f} TL")
        self.lbl_received.setText(f"Alınan: {self.record.total_received_payment:,.2f} TL")
        self.lbl_expense.setText(f"Gider: {self.record.total_expense:,.2f} TL")
        balance = self.record.remaining_balance
        self.lbl_balance.setText(f"Kalan: {balance:,.2f} TL")
        
        if balance > 0:
            self.lbl_balance.setStyleSheet("font-size: 14px; font-weight: bold; color: #e74c3c;") # Red if debt
        else:
            self.lbl_balance.setStyleSheet("font-size: 14px; font-weight: bold; color: #27ae60;") # Green if paid
            
        # Update Table
        self.table.setRowCount(0)
        # Sort transactions by date descending
        self.sorted_transactions = sorted(self.record.transactions, key=lambda t: t.date, reverse=True)
        
        for row, trans in enumerate(self.sorted_transactions):
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(trans.date.strftime("%d.%m.%Y")))
            self.table.setItem(row, 1, QTableWidgetItem(trans.type))
            self.table.setItem(row, 2, QTableWidgetItem(f"{trans.amount:,.2f}"))
            self.table.setItem(row, 3, QTableWidgetItem(trans.description))

    def add_transaction(self):
        dialog = TransactionFormDialog(self)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_data()
            transaction = FinancialTransaction(
                type=data["type"],
                amount=data["amount"],
                date=data["date"],
                description=data["description"]
            )
            
            # Add to record
            self.record.transactions.append(transaction)
            
            # Save via storage
            try:
                self.storage.update_customer(self.record.id, {"transactions": self.record.transactions})
                
                # Log it
                log = ActivityLogEntry(
                    action="TRANSACTION_ADD",
                    record_id=self.record.id,
                    record_name=self.record.name,
                    details=f"{transaction.type}: {transaction.amount} - {transaction.description}"
                )
                self.storage.logger.append(log)
                
                self.refresh_ui()
                QMessageBox.information(self, "Başarılı", "Finansal hareket eklendi.")
                
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Kaydedilirken hata oluştu: {str(e)}")

    def delete_transaction(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Uyarı", "Lütfen silinecek hareketi seçin.")
            return
            
        transaction = self.sorted_transactions[row]
        
        confirm = QMessageBox.question(
            self,
            "Onay",
            f"{transaction.date.strftime('%d.%m.%Y')} tarihli {transaction.amount:,.2f} TL tutarındaki işlem silinsin mi?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if confirm == QMessageBox.Yes:
            try:
                self.record.transactions.remove(transaction)
                self.storage.update_customer(self.record.id, {"transactions": self.record.transactions})
                
                # Log
                log = ActivityLogEntry(
                    action="TRANSACTION_DELETE",
                    record_id=self.record.id,
                    record_name=self.record.name,
                    details=f"Silinen işlem: {transaction.type} - {transaction.amount}"
                )
                self.storage.logger.append(log)
                
                self.refresh_ui()
                
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Silinirken hata oluştu: {str(e)}")

    def edit_customer(self):
        dialog = CustomerFormDialog(self, self.record)
        if dialog.exec() == QDialog.Accepted:
            updated_record = dialog.build_record()
            # We need to update the storage
            try:
                # Convert to dict but exclude id (though update_customer handles it by ID)
                # update_customer expects a dict of fields to update
                # IMPORTANT: Use vars() to keep date objects as date objects. to_dict() converts them to strings,
                # which causes errors when storage tries to save (it expects date objects to call isoformat on).
                data = vars(updated_record).copy()
                data.pop("id", None)
                
                # We should NOT overwrite transactions if the form doesn't handle them (it preserves them in build_record)
                # But to be safe, let's just pass the fields we know changed or all of them.
                
                self.storage.update_customer(self.record.id, data)
                
                # Update local record reference
                # We need to reload it or just update the fields
                self.record = updated_record 
                # Note: updated_record from form might not have the latest transactions if we added some and didn't pass them to the form?
                # Actually CustomerFormDialog.build_record preserves transactions from self.record.transactions
                # So if we passed self.record to the dialog, it should be fine.
                
                self.refresh_ui()
                
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Güncellenirken hata oluştu: {str(e)}")
