"""
نافذة إنشاء مرتجع مشتريات
Purchase return creation dialog - Arabic RTL
"""
from decimal import Decimal

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from src.services.purchase_return_service import (
    PurchaseReturnService,
    PurchaseReturnServiceError,
)


class PurchaseReturnDialog(QDialog):
    """نافذة إنشاء مرتجع مشتريات."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("مرتجع مشتريات جديد")
        self.setMinimumSize(800, 550)
        self._invoice = None
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        form = QFormLayout()
        self.invoice_combo = QComboBox()
        self.invoice_combo.addItem("-- اختر فاتورة المشتريات --", None)
        for inv in PurchaseReturnService.get_invoices_for_return():
            label = f"{inv.invoice_number} - {inv.supplier.name if inv.supplier else ''} - {inv.net_total}"
            self.invoice_combo.addItem(label, inv.id)
        self.invoice_combo.currentIndexChanged.connect(self._on_invoice_changed)
        form.addRow("فاتورة المشتريات:", self.invoice_combo)

        self.notes_input = QLineEdit()
        self.notes_input.setPlaceholderText("ملاحظات")
        form.addRow("ملاحظات:", self.notes_input)

        layout.addLayout(form)

        items_group = QGroupBox("بنود المرتجع")
        items_layout = QVBoxLayout(items_group)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "المنتج",
            "الوحدة",
            "الكمية",
            "سعر الوحدة",
            "الإجمالي",
            "",
        ])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)

        items_layout.addWidget(self.table)
        layout.addWidget(items_group)

        self.total_label = QLabel("0.00")
        self.total_label.setStyleSheet("font-weight: bold; font-size: 14px;")
        form.addRow("الإجمالي:", self.total_label)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _on_invoice_changed(self) -> None:
        invoice_id = self.invoice_combo.currentData()
        if not invoice_id:
            self._invoice = None
            self.table.setRowCount(0)
            self._update_totals()
            return
        self._invoice = PurchaseReturnService.get_invoice(invoice_id)
        if not self._invoice:
            return
        self._load_invoice_items()

    def _load_invoice_items(self) -> None:
        self.table.setRowCount(0)
        if not self._invoice or not self._invoice.items:
            return
        for item in self._invoice.items:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(item.product.name_ar if item.product else ""))
            self.table.setItem(row, 1, QTableWidgetItem(item.unit.name_ar if item.unit else ""))
            qty_spin = QSpinBox()
            qty_spin.setMinimum(0)
            qty_spin.setMaximum(99999)
            qty_spin.setValue(int(float(item.quantity)))
            qty_spin.valueChanged.connect(self._update_totals)
            self.table.setCellWidget(row, 2, qty_spin)
            price_edit = QLineEdit(str(item.unit_price))
            price_edit.setReadOnly(True)
            self.table.setCellWidget(row, 3, price_edit)
            self.table.setItem(row, 4, QTableWidgetItem(""))
            del_btn = QPushButton("حذف")
            del_btn.clicked.connect(self._on_delete_row)
            self.table.setCellWidget(row, 5, del_btn)
            row_data = {
                "purchase_invoice_item_id": item.id,
                "product_id": item.product_id,
                "unit_id": item.unit_id,
            }
            self.table.item(row, 0).setData(Qt.ItemDataRole.UserRole, row_data)
        self._update_totals()

    def _on_delete_row(self) -> None:
        btn = self.sender()
        if btn:
            for row in range(self.table.rowCount()):
                if self.table.cellWidget(row, 5) == btn:
                    self.table.removeRow(row)
                    break
        self._update_totals()

    def _update_totals(self) -> None:
        total = Decimal("0")
        for row in range(self.table.rowCount()):
            qty_w = self.table.cellWidget(row, 2)
            price_w = self.table.cellWidget(row, 3)
            total_w = self.table.item(row, 4)
            if qty_w and price_w and total_w:
                try:
                    qty = int(qty_w.value()) if hasattr(qty_w, "value") else int(qty_w.text() or 0)
                    price = Decimal(str(price_w.text() or 0))
                    row_total = qty * price
                    total += row_total
                    total_w.setText(f"{row_total:.2f}")
                except (ValueError, TypeError):
                    total_w.setText("")
        self.total_label.setText(f"{total:.2f}")

    def _on_save(self) -> None:
        invoice_id = self.invoice_combo.currentData()
        if not invoice_id:
            QMessageBox.warning(self, "تنبيه", "يرجى اختيار فاتورة المشتريات.")
            return

        items = []
        for row in range(self.table.rowCount()):
            item0 = self.table.item(row, 0)
            if not item0:
                continue
            row_data = item0.data(Qt.ItemDataRole.UserRole)
            if not row_data:
                continue
            qty_w = self.table.cellWidget(row, 2)
            price_w = self.table.cellWidget(row, 3)
            if not qty_w or not price_w:
                continue
            try:
                qty = int(qty_w.value()) if hasattr(qty_w, "value") else float(qty_w.text() or 0)
                price = float(price_w.text() or 0)
            except (ValueError, TypeError):
                continue
            if qty <= 0:
                continue
            items.append({
                "purchase_invoice_item_id": row_data.get("purchase_invoice_item_id"),
                "product_id": row_data["product_id"],
                "unit_id": row_data["unit_id"],
                "quantity": qty,
                "unit_price": price,
            })

        if not items:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال بند واحد على الأقل بكمية أكبر من صفر.")
            return

        try:
            PurchaseReturnService.create_purchase_return(
                purchase_invoice_id=invoice_id,
                items=items,
                notes=self.notes_input.text().strip() or None,
            )
            self.accept()
        except PurchaseReturnServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))
