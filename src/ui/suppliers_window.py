"""
نافذة إدارة الموردين
Suppliers management window - Arabic RTL
"""
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QHBoxLayout,
    QHeaderView,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.core.permissions import PermissionCode, has_permission
from src.models.party import Supplier
from src.services.supplier_service import SupplierService, SupplierServiceError

if TYPE_CHECKING:
    from src.models.user import User

from src.ui.supplier_dialog import SupplierDialog
from src.ui.supplier_payment_dialog import SupplierPaymentDialog
from src.ui.supplier_statement_dialog import SupplierStatementDialog
from src.ui.theme import SPACE_MD, SPACE_XL


class SuppliersWindow(QMainWindow):
    """نافذة إدارة الموردين."""

    def __init__(self, user: "User", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("إدارة الموردين - بقالة العامري")
        self.setMinimumSize(900, 600)
        self.setup_ui()

    def setup_ui(self) -> None:
        central = QWidget()
        central.setStyleSheet("background-color: #f5f5f5;")
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(SPACE_MD)
        layout.setContentsMargins(SPACE_XL, SPACE_XL, SPACE_XL, SPACE_MD)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(SPACE_MD)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("بحث بالاسم أو الهاتف...")
        self.search_input.textChanged.connect(self._on_search)
        toolbar.addWidget(self.search_input)

        self.include_inactive_check = QCheckBox("عرض المعطلين")
        self.include_inactive_check.stateChanged.connect(self._on_search)
        toolbar.addWidget(self.include_inactive_check)

        self.refresh_btn = QPushButton("تحديث")
        self.refresh_btn.clicked.connect(self._load_suppliers)
        toolbar.addWidget(self.refresh_btn)

        layout.addLayout(toolbar)

        actions = QHBoxLayout()
        actions.setSpacing(SPACE_MD)
        can_edit = has_permission(self.user, PermissionCode.SUPPLIERS_MANAGE)
        if can_edit:
            add_btn = QPushButton("إضافة مورد")
            add_btn.clicked.connect(self._on_add)
            add_btn.setStyleSheet("background-color: #2d7d7d; color: white; font-weight: bold; border: none;")
            actions.addWidget(add_btn)
        layout.addLayout(actions)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "الاسم",
            "الهاتف",
            "العنوان",
            "الرصيد المستحق",
            "سداد",
            "كشف حساب",
            "تعديل",
        ])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setDefaultSectionSize(36)
        layout.addWidget(self.table)

        self._load_suppliers()

    def _load_suppliers(self) -> None:
        query = self.search_input.text().strip()
        include_inactive = self.include_inactive_check.isChecked()
        suppliers = SupplierService.search_suppliers(
            query=query,
            include_inactive=include_inactive,
        )
        self._populate_table(suppliers)

    def _on_search(self) -> None:
        self._load_suppliers()

    def _populate_table(self, suppliers: list[Supplier]) -> None:
        self.table.setRowCount(len(suppliers))
        can_edit = has_permission(self.user, PermissionCode.SUPPLIERS_MANAGE)

        for row, s in enumerate(suppliers):
            name_item = QTableWidgetItem(s.name)
            name_item.setData(Qt.ItemDataRole.UserRole, s.id)
            self.table.setItem(row, 0, name_item)
            self.table.setItem(row, 1, QTableWidgetItem(s.phone or ""))
            self.table.setItem(row, 2, QTableWidgetItem((s.address or "")[:30]))
            self.table.setItem(row, 3, QTableWidgetItem(str(s.account_balance)))

            if s.account_balance > 0:
                pay_btn = QPushButton("تسجيل دفعة")
                pay_btn.clicked.connect(lambda checked, sup=s: self._on_pay(sup))
                self.table.setCellWidget(row, 4, pay_btn)
            else:
                self.table.setItem(row, 4, QTableWidgetItem(""))

            stmt_btn = QPushButton("كشف حساب")
            stmt_btn.clicked.connect(lambda checked, sup=s: self._on_statement(sup))
            self.table.setCellWidget(row, 5, stmt_btn)

            if can_edit:
                edit_btn = QPushButton("تعديل")
                edit_btn.clicked.connect(lambda checked, sup=s: self._on_edit(sup))
                self.table.setCellWidget(row, 6, edit_btn)
            else:
                self.table.setItem(row, 6, QTableWidgetItem(""))

    def _on_add(self) -> None:
        dlg = SupplierDialog(supplier=None, parent=self)
        if dlg.exec():
            self._load_suppliers()

    def _on_edit(self, supplier: Supplier) -> None:
        s = SupplierService.get_supplier(supplier.id)
        if not s:
            QMessageBox.warning(self, "تنبيه", "المورد غير موجود.")
            return
        dlg = SupplierDialog(supplier=s, parent=self)
        if dlg.exec():
            self._load_suppliers()

    def _on_pay(self, supplier: Supplier) -> None:
        s = SupplierService.get_supplier(supplier.id)
        if not s:
            QMessageBox.warning(self, "تنبيه", "المورد غير موجود.")
            return
        if s.account_balance <= 0:
            QMessageBox.information(self, "معلومة", "لا يوجد رصيد مستحق لهذا المورد.")
            return
        dlg = SupplierPaymentDialog(supplier=s, parent=self)
        if dlg.exec():
            self._load_suppliers()

    def _on_statement(self, supplier: Supplier) -> None:
        s = SupplierService.get_supplier(supplier.id)
        if not s:
            QMessageBox.warning(self, "تنبيه", "المورد غير موجود.")
            return
        dlg = SupplierStatementDialog(supplier=s, parent=self)
        dlg.exec()
