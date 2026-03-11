"""
نافذة إغلاق وردية
Close shift dialog - Arabic RTL
"""
from decimal import Decimal

from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QLabel,
    QLineEdit,
    QMessageBox,
    QVBoxLayout,
    QWidget,
)

from src.services.shift_service import ShiftService, ShiftServiceError


class CloseShiftDialog(QDialog):
    """نافذة إغلاق الوردية."""

    def __init__(self, shift_id: int, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.shift_id = shift_id
        self.setWindowTitle("إغلاق الوردية")
        self.setMinimumWidth(400)
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        try:
            summary = ShiftService.get_shift_summary(self.shift_id)
        except ShiftServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))
            self.reject()
            return

        shift = summary["shift"]
        cashier_name = shift.cashier.full_name if shift.cashier else "—"
        opened = shift.opened_at.strftime("%Y-%m-%d %H:%M") if shift.opened_at else "—"

        info_group = QGroupBox("ملخص الوردية")
        info_layout = QFormLayout(info_group)
        info_layout.addRow("الكاشير:", QLabel(cashier_name))
        info_layout.addRow("تاريخ الفتح:", QLabel(opened))
        info_layout.addRow("الرصيد الافتتاحي:", QLabel(f"{summary['opening_balance']:.2f}"))
        info_layout.addRow("المبيعات النقدية:", QLabel(f"{summary['cash_sales']:.2f}"))
        info_layout.addRow("المرتجعات النقدية:", QLabel(f"-{summary['cash_returns']:.2f}"))
        info_layout.addRow("المصروفات:", QLabel(f"-{summary['expenses']:.2f}"))
        info_layout.addRow("الرصيد المتوقع:", QLabel(f"{summary['expected_balance']:.2f}"))
        layout.addWidget(info_group)

        form = QFormLayout()
        self.actual_input = QLineEdit()
        self.actual_input.setPlaceholderText("أدخل الرصيد الفعلي في الصندوق")
        self.actual_input.setText(str(summary["expected_balance"]))
        self.actual_input.setFocus()
        form.addRow("الرصيد الفعلي:*", self.actual_input)
        layout.addLayout(form)

        self.expected_balance = summary["expected_balance"]
        self.diff_label = QLabel()
        self.diff_label.setStyleSheet("font-weight: bold; font-size: 13px;")
        self._update_diff()
        self.actual_input.textChanged.connect(self._update_diff)
        layout.addWidget(self.diff_label)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_ok)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _update_diff(self) -> None:
        try:
            actual = Decimal(self.actual_input.text().strip() or "0")
            diff = actual - self.expected_balance
            if diff > 0:
                self.diff_label.setText(f"الفرق: +{diff:.2f} (زيادة)")
                self.diff_label.setStyleSheet("font-weight: bold; color: green;")
            elif diff < 0:
                self.diff_label.setText(f"الفرق: {diff:.2f} (نقص)")
                self.diff_label.setStyleSheet("font-weight: bold; color: red;")
            else:
                self.diff_label.setText("الفرق: 0.00 (متطابق)")
                self.diff_label.setStyleSheet("font-weight: bold; color: blue;")
        except Exception:
            self.diff_label.setText("")

    def _on_ok(self) -> None:
        try:
            actual = Decimal(self.actual_input.text().strip() or "0")
        except Exception:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال رصيد صحيح.")
            return
        if actual < 0:
            QMessageBox.warning(self, "تنبيه", "الرصيد لا يمكن أن يكون سالباً.")
            return
        try:
            ShiftService.close_shift(self.shift_id, actual)
            self.accept()
        except ShiftServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))
