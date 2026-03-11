"""
نافذة إدارة المصروفات
Expenses management window - Arabic RTL
"""
from datetime import date
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.core.permissions import PermissionCode, has_permission
from src.services.expense_service import ExpenseService, ExpenseServiceError

if TYPE_CHECKING:
    from src.models.user import User

from src.ui.expense_dialog import ExpenseDialog
from src.ui.theme import SPACE_MD, SPACE_XL


class ExpensesWindow(QMainWindow):
    """نافذة إدارة المصروفات."""

    def __init__(self, user: "User", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("إدارة المصروفات - بقالة العامري")
        self.setMinimumSize(800, 500)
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
        self.category_combo = QComboBox()
        self.category_combo.addItem("-- جميع التصنيفات --", None)
        for cat_id, cat_name in ExpenseService.get_categories():
            self.category_combo.addItem(cat_name, cat_id)
        self.category_combo.currentIndexChanged.connect(self._on_filter)
        toolbar.addWidget(self.category_combo)

        toolbar.addWidget(QLabel("من:"))
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDate(date(date.today().year, date.today().month, 1))
        toolbar.addWidget(self.date_from)

        toolbar.addWidget(QLabel("إلى:"))
        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(date.today())
        toolbar.addWidget(self.date_to)

        filter_btn = QPushButton("تطبيق الفلتر")
        filter_btn.clicked.connect(self._load_expenses)
        toolbar.addWidget(filter_btn)

        self.refresh_btn = QPushButton("تحديث")
        self.refresh_btn.clicked.connect(self._load_expenses)
        toolbar.addWidget(self.refresh_btn)

        layout.addLayout(toolbar)

        actions = QHBoxLayout()
        actions.setSpacing(SPACE_MD)
        can_edit = has_permission(self.user, PermissionCode.EXPENSES_MANAGE)
        if can_edit:
            add_btn = QPushButton("إضافة مصروف")
            add_btn.clicked.connect(self._on_add)
            add_btn.setStyleSheet("background-color: #2d7d7d; color: white; font-weight: bold; border: none;")
            actions.addWidget(add_btn)
        layout.addLayout(actions)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "التاريخ",
            "التصنيف",
            "المبلغ",
            "رقم الإيصال",
            "الوصف",
            "تعديل",
            "حذف",
        ])
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setDefaultSectionSize(36)
        layout.addWidget(self.table)

        self._load_expenses()

    def _on_filter(self) -> None:
        self._load_expenses()

    def _load_expenses(self) -> None:
        category_id = self.category_combo.currentData()
        date_from = self.date_from.date().toPython()
        date_to = self.date_to.date().toPython()
        expenses = ExpenseService.search_expenses(
            category_id=category_id,
            date_from=date_from,
            date_to=date_to,
        )
        self._populate_table(expenses)

    def _populate_table(self, expenses: list[dict]) -> None:
        self.table.setRowCount(len(expenses))
        can_edit = has_permission(self.user, PermissionCode.EXPENSES_MANAGE)

        for row, e in enumerate(expenses):
            self.table.setItem(row, 0, QTableWidgetItem(str(e["expense_date"])))
            self.table.setItem(row, 1, QTableWidgetItem(e["category_name"]))
            self.table.setItem(row, 2, QTableWidgetItem(f"{e['amount']:.2f}"))
            self.table.setItem(row, 3, QTableWidgetItem(e.get("receipt_number", "") or ""))
            self.table.setItem(row, 4, QTableWidgetItem((e.get("description", "") or "")[:50]))

            if can_edit:
                edit_btn = QPushButton("تعديل")
                edit_btn.clicked.connect(lambda checked, d=e: self._on_edit(d))
                self.table.setCellWidget(row, 5, edit_btn)
                del_btn = QPushButton("حذف")
                del_btn.clicked.connect(lambda checked, d=e: self._on_delete(d))
                self.table.setCellWidget(row, 6, del_btn)
            else:
                self.table.setItem(row, 5, QTableWidgetItem(""))
                self.table.setItem(row, 6, QTableWidgetItem(""))

    def _on_add(self) -> None:
        dlg = ExpenseDialog(expense_data=None, parent=self)
        if dlg.exec():
            self._load_expenses()

    def _on_edit(self, expense_data: dict) -> None:
        dlg = ExpenseDialog(expense_data=expense_data, parent=self)
        if dlg.exec():
            self._load_expenses()

    def _on_delete(self, expense_data: dict) -> None:
        reply = QMessageBox.question(
            self,
            "تأكيد الحذف",
            f"هل تريد حذف المصروف بمبلغ {expense_data['amount']:.2f}؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        try:
            ExpenseService.delete_expense(expense_data["id"])
            self._load_expenses()
        except ExpenseServiceError as e:
            QMessageBox.warning(self, "تنبيه", str(e))
