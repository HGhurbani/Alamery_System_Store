"""
نافذة فتح وردية
Open shift dialog - Arabic RTL
"""
from decimal import Decimal

from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QVBoxLayout,
    QWidget,
)

from src.services.shift_service import ShiftService, ShiftServiceError


class OpenShiftDialog(QDialog):
    """نافذة فتح وردية جديدة."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("فتح وردية")
        self.setMinimumWidth(350)
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        form = QFormLayout()
        self.balance_input = QLineEdit("0")
        self.balance_input.setPlaceholderText("الرصيد الافتتاحي في الصندوق")
        self.balance_input.setFocus()
        form.addRow("الرصيد الافتتاحي:*", self.balance_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_ok)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _on_ok(self) -> None:
        try:
            balance = Decimal(self.balance_input.text().strip() or "0")
        except Exception:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال رصيد صحيح.")
            return
        if balance < 0:
            QMessageBox.warning(self, "تنبيه", "الرصيد لا يمكن أن يكون سالباً.")
            return
        try:
            ShiftService.open_shift(opening_balance=balance)
            self.accept()
        except ShiftServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))
