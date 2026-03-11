"""
نافذة تسجيل دفعة للمورد
Supplier payment dialog - Arabic RTL
"""
from datetime import date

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

from src.models.party import Supplier
from src.services.supplier_service import SupplierService, SupplierServiceError


class SupplierPaymentDialog(QDialog):
    """نافذة تسجيل دفعة للمورد."""

    def __init__(self, supplier: Supplier, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.supplier = supplier
        self.setWindowTitle(f"دفعة للمورد - {supplier.name}")
        self.setMinimumWidth(350)
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        info = QLabel(
            f"المورد: {self.supplier.name}\n"
            f"الرصيد المستحق للمورد: {self.supplier.account_balance}"
        )
        info.setStyleSheet("font-weight: bold; padding: 8px; background: #f5f5f5; border-radius: 4px;")
        layout.addWidget(info)

        form = QFormLayout()
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("المبلغ المراد دفعه")
        form.addRow("المبلغ:*", self.amount_input)

        self.payment_date_input = QDateEdit()
        self.payment_date_input.setDate(date.today())
        self.payment_date_input.setCalendarPopup(True)
        form.addRow("تاريخ الدفع:", self.payment_date_input)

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

        supplier = SupplierService.get_supplier(self.supplier.id)
        if not supplier:
            QMessageBox.critical(self, "خطأ", "المورد غير موجود.")
            return

        if amount > supplier.account_balance:
            QMessageBox.warning(
                self,
                "تنبيه",
                f"المبلغ المدخل ({amount}) أكبر من الرصيد المستحق للمورد ({supplier.account_balance})."
            )
            return

        try:
            SupplierService.register_supplier_payment(
                supplier_id=self.supplier.id,
                amount=amount,
                payment_date=self.payment_date_input.date().toPython(),
                notes=self.notes_input.text().strip() or None,
            )
            self.accept()
        except SupplierServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))
