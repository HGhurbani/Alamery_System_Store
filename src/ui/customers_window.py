"""
نافذة إدارة العملاء
Customers management window - Arabic RTL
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
from src.models.party import Customer
from src.services.customer_service import CustomerService, CustomerServiceError

if TYPE_CHECKING:
    from src.models.user import User

from src.ui.customer_dialog import CustomerDialog
from src.ui.customer_statement_dialog import CustomerStatementDialog
from src.ui.debt_payment_dialog import DebtPaymentDialog
from src.ui.theme import SPACE_MD, SPACE_XL


class CustomersWindow(QMainWindow):
    """نافذة إدارة العملاء والديون."""

    def __init__(self, user: "User", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("إدارة العملاء والديون - بقالة العامري")
        self.setMinimumSize(900, 600)
        self.setup_ui()

    def setup_ui(self) -> None:
        central = QWidget()
        central.setStyleSheet("background-color: #f5f5f5;")
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(SPACE_MD)
        layout.setContentsMargins(SPACE_XL, SPACE_XL, SPACE_XL, SPACE_MD)

        # شريط البحث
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
        self.refresh_btn.clicked.connect(self._load_customers)
        toolbar.addWidget(self.refresh_btn)

        layout.addLayout(toolbar)

        # أزرار الإجراءات
        actions = QHBoxLayout()
        actions.setSpacing(SPACE_MD)
        can_edit = has_permission(self.user, PermissionCode.CUSTOMERS_MANAGE)
        if can_edit:
            add_btn = QPushButton("إضافة عميل")
            add_btn.clicked.connect(self._on_add)
            add_btn.setStyleSheet("background-color: #2d7d7d; color: white; font-weight: bold; border: none;")
            actions.addWidget(add_btn)
        layout.addLayout(actions)

        # جدول العملاء
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "الاسم",
            "الهاتف",
            "العنوان",
            "حد الائتمان",
            "الرصيد المدين",
            "سداد",
            "كشف حساب",
            "تعديل",
        ])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setDefaultSectionSize(36)
        layout.addWidget(self.table)

        self._load_customers()

    def _load_customers(self) -> None:
        query = self.search_input.text().strip()
        include_inactive = self.include_inactive_check.isChecked()
        customers = CustomerService.search_customers(
            query=query,
            include_inactive=include_inactive,
        )
        self._populate_table(customers)

    def _on_search(self) -> None:
        self._load_customers()

    def _populate_table(self, customers: list[Customer]) -> None:
        self.table.setRowCount(len(customers))
        can_edit = has_permission(self.user, PermissionCode.CUSTOMERS_MANAGE)

        for row, c in enumerate(customers):
            name_item = QTableWidgetItem(c.name)
            name_item.setData(Qt.ItemDataRole.UserRole, c.id)
            self.table.setItem(row, 0, name_item)
            self.table.setItem(row, 1, QTableWidgetItem(c.phone or ""))
            self.table.setItem(row, 2, QTableWidgetItem((c.address or "")[:30]))
            self.table.setItem(row, 3, QTableWidgetItem(str(c.credit_limit)))
            balance_item = QTableWidgetItem(str(c.debt_balance))
            if c.debt_balance > 0 and c.credit_limit > 0 and c.debt_balance > c.credit_limit:
                balance_item.setForeground(Qt.GlobalColor.darkRed)
            self.table.setItem(row, 4, balance_item)

            if c.debt_balance > 0:
                pay_btn = QPushButton("سداد دين")
                pay_btn.clicked.connect(lambda checked, cust=c: self._on_pay_debt(cust))
                self.table.setCellWidget(row, 5, pay_btn)
            else:
                self.table.setItem(row, 5, QTableWidgetItem(""))

            stmt_btn = QPushButton("كشف حساب")
            stmt_btn.clicked.connect(lambda checked, cust=c: self._on_statement(cust))
            self.table.setCellWidget(row, 6, stmt_btn)

            if can_edit:
                edit_btn = QPushButton("تعديل")
                edit_btn.clicked.connect(lambda checked, cust=c: self._on_edit(cust))
                self.table.setCellWidget(row, 7, edit_btn)
            else:
                self.table.setItem(row, 7, QTableWidgetItem(""))

    def _on_add(self) -> None:
        dlg = CustomerDialog(customer=None, parent=self)
        if dlg.exec():
            self._load_customers()

    def _on_edit(self, customer: Customer) -> None:
        c = CustomerService.get_customer(customer.id)
        if not c:
            QMessageBox.warning(self, "تنبيه", "العميل غير موجود.")
            return
        dlg = CustomerDialog(customer=c, parent=self)
        if dlg.exec():
            self._load_customers()

    def _on_pay_debt(self, customer: Customer) -> None:
        c = CustomerService.get_customer(customer.id)
        if not c:
            QMessageBox.warning(self, "تنبيه", "العميل غير موجود.")
            return
        if c.debt_balance <= 0:
            QMessageBox.information(self, "معلومة", "لا يوجد رصيد مدين لهذا العميل.")
            return
        dlg = DebtPaymentDialog(customer=c, parent=self)
        if dlg.exec():
            self._load_customers()

    def _on_statement(self, customer: Customer) -> None:
        c = CustomerService.get_customer(customer.id)
        if not c:
            QMessageBox.warning(self, "تنبيه", "العميل غير موجود.")
            return
        dlg = CustomerStatementDialog(customer=c, parent=self)
        dlg.exec()
