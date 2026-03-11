"""
نافذة تسجيل سداد دين
Debt payment dialog - Arabic RTL
"""
from datetime import date

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QVBoxLayout,
    QWidget,
)

from src.models.party import Customer
from src.services.customer_service import CustomerService, CustomerServiceError


class DebtPaymentDialog(QDialog):
    """نافذة تسجيل سداد دين."""

    def __init__(self, customer: Customer, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.customer = customer
        self.setWindowTitle(f"سداد دين - {customer.name}")
        self.setMinimumWidth(350)
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        # معلومات العميل
        info = QLabel(
            f"العميل: {self.customer.name}\n"
            f"الرصيد المدين الحالي: {self.customer.debt_balance}"
        )
        info.setStyleSheet("font-weight: bold; padding: 8px; background: #f5f5f5; border-radius: 4px;")
        layout.addWidget(info)

        form = QFormLayout()
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("المبلغ المراد سداده")
        form.addRow("المبلغ:*", self.amount_input)

        self.payment_date_input = QDateEdit()
        self.payment_date_input.setDate(date.today())
        self.payment_date_input.setCalendarPopup(True)
        form.addRow("تاريخ السداد:", self.payment_date_input)

        self.notes_input = QLineEdit()
        self.notes_input.setPlaceholderText("ملاحظات اختيارية")
        form.addRow("ملاحظات:", self.notes_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _on_save(self) -> None:
        try:
            amount = float(self.amount_input.text().replace(",", "").strip())
        except ValueError:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال مبلغ صحيح.")
            return

        if amount <= 0:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال مبلغ أكبر من صفر.")
            return

        # إعادة جلب الرصيد الحالي
        customer = CustomerService.get_customer(self.customer.id)
        if not customer:
            QMessageBox.critical(self, "خطأ", "العميل غير موجود.")
            return

        if amount > customer.debt_balance:
            QMessageBox.warning(
                self,
                "تنبيه",
                f"المبلغ المدخل ({amount}) أكبر من الرصيد المدين ({customer.debt_balance})."
            )
            return

        try:
            CustomerService.register_debt_payment(
                customer_id=self.customer.id,
                amount=amount,
                payment_date=self.payment_date_input.date().toPython(),
                notes=self.notes_input.text().strip() or None,
            )
            self.accept()
        except CustomerServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))
