"""
نافذة إضافة/تعديل مورد
Supplier add/edit dialog - Arabic RTL, clean form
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

from src.models.party import Supplier
from src.ui.theme import SPACE_LG, SPACE_XL
from src.services.supplier_service import SupplierService, SupplierServiceError


class SupplierDialog(QDialog):
    """نافذة إضافة أو تعديل مورد."""

    def __init__(self, supplier: Supplier | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.supplier = supplier
        self.setWindowTitle("تعديل مورد" if supplier else "إضافة مورد")
        self.setMinimumWidth(400)
        self.setup_ui()
        if supplier:
            self._load_supplier()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(SPACE_LG)
        layout.setContentsMargins(SPACE_XL, SPACE_XL, SPACE_XL, SPACE_XL)

        form = QFormLayout()
        form.setSpacing(SPACE_LG)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("اسم المورد")
        form.addRow("الاسم:*", self.name_input)

        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("رقم الهاتف")
        form.addRow("الهاتف:", self.phone_input)

        self.address_input = QTextEdit()
        self.address_input.setPlaceholderText("العنوان")
        self.address_input.setMaximumHeight(80)
        form.addRow("العنوان:", self.address_input)

        if self.supplier:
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

    def _load_supplier(self) -> None:
        if not self.supplier:
            return
        s = self.supplier
        self.name_input.setText(s.name or "")
        self.phone_input.setText(s.phone or "")
        self.address_input.setPlainText(s.address or "")
        if hasattr(self, "balance_label"):
            self.balance_label.setText(str(s.account_balance))
        self.notes_input.setText(s.notes or "")

    def _on_save(self) -> None:
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال اسم المورد.")
            return

        try:
            if self.supplier:
                SupplierService.update_supplier(
                    supplier_id=self.supplier.id,
                    name=name,
                    phone=self.phone_input.text().strip() or None,
                    address=self.address_input.toPlainText().strip() or None,
                    is_active=True,
                    notes=self.notes_input.text().strip() or None,
                )
            else:
                SupplierService.create_supplier(
                    name=name,
                    phone=self.phone_input.text().strip() or None,
                    address=self.address_input.toPlainText().strip() or None,
                    notes=self.notes_input.text().strip() or None,
                )
            self.accept()
        except SupplierServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))
