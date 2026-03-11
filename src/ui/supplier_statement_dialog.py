"""
نافذة كشف حساب المورد
Supplier account statement dialog - Arabic RTL
"""
from PySide6.QtWidgets import (
    QDialog,
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.models.party import Supplier
from src.services.supplier_service import SupplierService


class SupplierStatementDialog(QDialog):
    """نافذة عرض كشف حساب المورد."""

    def __init__(self, supplier: Supplier, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.supplier = supplier
        self.setWindowTitle(f"كشف حساب - {supplier.name}")
        self.setMinimumSize(700, 500)
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        supplier = SupplierService.get_supplier(self.supplier.id)
        if not supplier:
            return

        info = QLabel(
            f"المورد: {supplier.name}\n"
            f"الهاتف: {supplier.phone or '-'}\n"
            f"الرصيد المستحق الحالي: {supplier.account_balance}"
        )
        info.setStyleSheet("font-weight: bold; padding: 8px; background: #f5f5f5; border-radius: 4px;")
        layout.addWidget(info)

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

        transactions = SupplierService.get_statement(supplier.id)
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
