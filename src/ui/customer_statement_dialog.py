"""
نافذة كشف حساب العميل
Customer account statement dialog - Arabic RTL
"""
from decimal import Decimal

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.models.party import Customer
from src.services.customer_service import CustomerService


class CustomerStatementDialog(QDialog):
    """نافذة عرض كشف حساب العميل."""

    def __init__(self, customer: Customer, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.customer = customer
        self.setWindowTitle(f"كشف حساب - {customer.name}")
        self.setMinimumSize(700, 500)
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        # معلومات العميل
        customer = CustomerService.get_customer(self.customer.id)
        if not customer:
            return

        info = QLabel(
            f"العميل: {customer.name}\n"
            f"الهاتف: {customer.phone or '-'}\n"
            f"حد الائتمان: {customer.credit_limit}\n"
            f"الرصيد المدين الحالي: {customer.debt_balance}"
        )
        info.setStyleSheet("font-weight: bold; padding: 8px; background: #f5f5f5; border-radius: 4px;")
        layout.addWidget(info)

        # جدول المعاملات
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "التاريخ",
            "البيان",
            "مدين",
            "دائن",
            "الرصيد",
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)

        transactions = CustomerService.get_statement(customer.id)
        self.table.setRowCount(len(transactions))

        for row, t in enumerate(transactions):
            date_str = str(t["date"]) if t["date"] else ""
            self.table.setItem(row, 0, QTableWidgetItem(date_str))
            self.table.setItem(row, 1, QTableWidgetItem(t["description"]))
            debit = t["debit"]
            credit = t["credit"]
            self.table.setItem(row, 2, QTableWidgetItem(str(debit) if debit else ""))
            self.table.setItem(row, 3, QTableWidgetItem(str(credit) if credit else ""))
            self.table.setItem(row, 4, QTableWidgetItem(str(t["balance"])))

        layout.addWidget(self.table)
