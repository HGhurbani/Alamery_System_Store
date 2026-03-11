"""
نافذة إضافة/تعديل عميل
Customer add/edit dialog - Arabic RTL
"""
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from src.models.party import Customer
from src.services.customer_service import CustomerService, CustomerServiceError


class CustomerDialog(QDialog):
    """نافذة إضافة أو تعديل عميل."""

    def __init__(self, customer: Customer | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.customer = customer
        self.setWindowTitle("تعديل عميل" if customer else "إضافة عميل")
        self.setMinimumWidth(400)
        self.setup_ui()
        if customer:
            self._load_customer()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        form = QFormLayout()
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("اسم العميل")
        form.addRow("الاسم:*", self.name_input)

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("رقم الهاتف")
        form.addRow("الهاتف:", self.phone_input)

        self.address_input = QTextEdit()
        self.address_input.setPlaceholderText("العنوان")
        self.address_input.setMaximumHeight(80)
        form.addRow("العنوان:", self.address_input)

        self.credit_limit_input = QLineEdit("0")
        self.credit_limit_input.setPlaceholderText("حد الائتمان")
        form.addRow("حد الائتمان:", self.credit_limit_input)

        if self.customer:
            self.balance_label = QLineEdit()
            self.balance_label.setReadOnly(True)
            self.balance_label.setStyleSheet("background: #f0f0f0;")
            form.addRow("الرصيد الحالي:", self.balance_label)

        self.notes_input = QLineEdit()
        self.notes_input.setPlaceholderText("ملاحظات")
        form.addRow("ملاحظات:", self.notes_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _load_customer(self) -> None:
        if not self.customer:
            return
        c = self.customer
        self.name_input.setText(c.name or "")
        self.phone_input.setText(c.phone or "")
        self.address_input.setPlainText(c.address or "")
        self.credit_limit_input.setText(str(c.credit_limit))
        if hasattr(self, "balance_label"):
            self.balance_label.setText(str(c.debt_balance))
        self.notes_input.setText(c.notes or "")

    def _on_save(self) -> None:
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال اسم العميل.")
            return

        try:
            credit_limit = float(self.credit_limit_input.text() or 0)
        except ValueError:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال رقم صحيح لحد الائتمان.")
            return

        if credit_limit < 0:
            QMessageBox.warning(self, "تنبيه", "حد الائتمان لا يمكن أن يكون سالباً.")
            return

        try:
            if self.customer:
                CustomerService.update_customer(
                    customer_id=self.customer.id,
                    name=name,
                    phone=self.phone_input.text().strip() or None,
                    address=self.address_input.toPlainText().strip() or None,
                    credit_limit=credit_limit,
                    is_active=True,
                    notes=self.notes_input.text().strip() or None,
                )
            else:
                CustomerService.create_customer(
                    name=name,
                    phone=self.phone_input.text().strip() or None,
                    address=self.address_input.toPlainText().strip() or None,
                    credit_limit=credit_limit,
                    notes=self.notes_input.text().strip() or None,
                )
            self.accept()
        except CustomerServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))
