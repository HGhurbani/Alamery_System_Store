"""
نافذة إضافة/تعديل مصروف
Expense add/edit dialog - Arabic RTL
"""
from datetime import date

from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from src.services.expense_service import ExpenseService, ExpenseServiceError
from src.ui.theme import SPACE_LG, SPACE_XL


class ExpenseDialog(QDialog):
    """نافذة إضافة أو تعديل مصروف."""

    def __init__(
        self,
        expense_data: dict | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.expense_data = expense_data
        self.setWindowTitle("تعديل مصروف" if expense_data else "إضافة مصروف")
        self.setMinimumWidth(400)
        self.setup_ui()
        if expense_data:
            self._load_expense()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(SPACE_LG)
        layout.setContentsMargins(SPACE_XL, SPACE_XL, SPACE_XL, SPACE_XL)

        form = QFormLayout()
        form.setSpacing(SPACE_LG)
        self.category_combo = QComboBox()
        self.category_combo.addItem("-- اختر التصنيف --", None)
        for cat_id, cat_name in ExpenseService.get_categories():
            self.category_combo.addItem(cat_name, cat_id)
        form.addRow("التصنيف:*", self.category_combo)

        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("0.00")
        form.addRow("المبلغ:*", self.amount_input)

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        form.addRow("التاريخ:*", self.date_input)

        self.receipt_input = QLineEdit()
        self.receipt_input.setPlaceholderText("رقم الإيصال")
        form.addRow("رقم الإيصال:", self.receipt_input)

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("وصف المصروف")
        self.description_input.setMaximumHeight(80)
        form.addRow("الوصف:", self.description_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _load_expense(self) -> None:
        if not self.expense_data:
            return
        d = self.expense_data
        idx = self.category_combo.findData(d["category_id"])
        if idx >= 0:
            self.category_combo.setCurrentIndex(idx)
        self.amount_input.setText(str(d["amount"]))
        qd = QDate(
            d["expense_date"].year,
            d["expense_date"].month,
            d["expense_date"].day,
        )
        self.date_input.setDate(qd)
        self.receipt_input.setText(d.get("receipt_number", "") or "")
        self.description_input.setPlainText(d.get("description", "") or "")

    def _on_save(self) -> None:
        category_id = self.category_combo.currentData()
        if not category_id:
            QMessageBox.warning(self, "تنبيه", "يرجى اختيار تصنيف المصروف.")
            return
        try:
            amount = float(self.amount_input.text().strip() or "0")
        except ValueError:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال مبلغ صحيح.")
            return
        if amount <= 0:
            QMessageBox.warning(self, "تنبيه", "المبلغ يجب أن يكون أكبر من صفر.")
            return
        expense_date = self.date_input.date().toPython()
        description = self.description_input.toPlainText().strip() or None
        receipt_number = self.receipt_input.text().strip() or None
        try:
            if self.expense_data:
                ExpenseService.update_expense(
                    expense_id=self.expense_data["id"],
                    category_id=category_id,
                    amount=amount,
                    expense_date=expense_date,
                    description=description,
                    receipt_number=receipt_number,
                )
            else:
                ExpenseService.create_expense(
                    category_id=category_id,
                    amount=amount,
                    expense_date=expense_date,
                    description=description,
                    receipt_number=receipt_number,
                )
            self.accept()
        except ExpenseServiceError as e:
            QMessageBox.warning(self, "تنبيه", str(e))
