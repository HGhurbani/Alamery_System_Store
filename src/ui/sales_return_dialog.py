"""
نافذة إنشاء مرتجع مبيعات
Sales return creation dialog - Arabic RTL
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
    QRadioButton,
    QSpinBox,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from src.services.customer_service import CustomerService
from src.services.product_service import ProductService
from src.services.sales_return_service import (
    RETURN_TYPE_CASH_REFUND,
    RETURN_TYPE_REPLACEMENT,
    RETURN_TYPE_TO_ACCOUNT,
    SalesReturnService,
    SalesReturnServiceError,
)


class SalesReturnDialog(QDialog):
    """نافذة إنشاء مرتجع مبيعات."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("مرتجع مبيعات جديد")
        self.setMinimumSize(800, 550)
        self._invoice = None
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        form = QFormLayout()
        self.invoice_combo = QComboBox()
        self.invoice_combo.addItem("-- اختر الفاتورة (اختياري) --", None)
        for inv in SalesReturnService.get_invoices_for_return():
            label = f"{inv.invoice_number} - {inv.net_total} - {inv.created_at.date() if inv.created_at else ''}"
            self.invoice_combo.addItem(label, inv.id)
        self.invoice_combo.currentIndexChanged.connect(self._on_invoice_changed)
        form.addRow("فاتورة المبيعات:", self.invoice_combo)

        self.return_type_group = QGroupBox("نوع المرتجع")
        type_layout = QVBoxLayout(self.return_type_group)
        self.radio_cash = QRadioButton("استرداد نقدي")
        self.radio_cash.setChecked(True)
        self.radio_account = QRadioButton("إرجاع لحساب العميل")
        self.radio_replacement = QRadioButton("استبدال منتج")
        type_layout.addWidget(self.radio_cash)
        type_layout.addWidget(self.radio_account)
        type_layout.addWidget(self.radio_replacement)
        self.radio_account.toggled.connect(self._on_return_type_changed)
        form.addRow(self.return_type_group)

        self.customer_combo = QComboBox()
        self.customer_combo.addItem("-- اختر العميل --", None)
        for c in CustomerService.search_customers():
            self.customer_combo.addItem(c.name, c.id)
        self.customer_combo.setEnabled(False)
        form.addRow("العميل (للإرجاع للحساب):", self.customer_combo)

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

        add_btn = QPushButton("إضافة بند يدوي")
        add_btn.clicked.connect(self._add_manual_row)
        items_layout.addWidget(self.table)
        items_layout.addWidget(add_btn)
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
        self._invoice = SalesReturnService.get_invoice(invoice_id)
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
            qty_spin.setMinimum(1)
            qty_spin.setMaximum(99999)
            qty_spin.setValue(int(float(item.quantity)))
            qty_spin.valueChanged.connect(self._update_totals)
            self.table.setCellWidget(row, 2, qty_spin)
            price_edit = QLineEdit(str(item.unit_price))
            price_edit.textChanged.connect(self._update_totals)
            self.table.setCellWidget(row, 3, price_edit)
            self.table.setItem(row, 4, QTableWidgetItem(""))
            del_btn = QPushButton("حذف")
            del_btn.clicked.connect(self._on_delete_row)
            self.table.setCellWidget(row, 5, del_btn)
            self.table.setRowHidden(row, False)
            row_data = {
                "product_id": item.product_id,
                "unit_id": item.unit_id,
                "batch_id": item.batch_id,
            }
            self.table.item(row, 0).setData(Qt.ItemDataRole.UserRole, row_data)
        if self._invoice.customer_id:
            idx = self.customer_combo.findData(self._invoice.customer_id)
            if idx >= 0:
                self.customer_combo.setCurrentIndex(idx)
        self._update_totals()

    def _add_manual_row(self) -> None:
        row = self.table.rowCount()
        self.table.insertRow(row)

        product_combo = QComboBox()
        product_combo.addItem("-- اختر المنتج --", None)
        for p in ProductService.search_products():
            product_combo.addItem(p.name_ar, p.id)
        self.table.setCellWidget(row, 0, product_combo)

        unit_combo = QComboBox()
        unit_combo.addItem("-- اختر الوحدة --", None)
        for unit_id, unit_name in ProductService.get_units():
            unit_combo.addItem(unit_name, unit_id)
        self.table.setCellWidget(row, 1, unit_combo)

        qty_spin = QSpinBox()
        qty_spin.setMinimum(1)
        qty_spin.setMaximum(99999)
        qty_spin.setValue(1)
        qty_spin.valueChanged.connect(self._update_totals)
        self.table.setCellWidget(row, 2, qty_spin)

        price_edit = QLineEdit("0")
        price_edit.textChanged.connect(self._update_totals)
        self.table.setCellWidget(row, 3, price_edit)

        self.table.setItem(row, 4, QTableWidgetItem(""))

        del_btn = QPushButton("حذف")
        del_btn.clicked.connect(self._on_delete_row)
        self.table.setCellWidget(row, 5, del_btn)

        self.table.cellWidget(row, 0).currentIndexChanged.connect(
            lambda: self._on_product_changed(row)
        )

    def _on_product_changed(self, row: int) -> None:
        product_combo = self.table.cellWidget(row, 0)
        unit_combo = self.table.cellWidget(row, 1)
        if not product_combo or not unit_combo:
            return
        product_id = product_combo.currentData()
        if not product_id:
            unit_combo.clear()
            unit_combo.addItem("-- اختر الوحدة --", None)
            return
        product = ProductService.get_product(product_id)
        if not product:
            return
        unit_combo.clear()
        unit_combo.addItem(product.unit.name_ar if product.unit else "--", product.base_unit_id)
        for pu in product.units or []:
            if pu.unit:
                unit_combo.addItem(pu.unit.name_ar, pu.unit_id)

    def _on_delete_row(self) -> None:
        btn = self.sender()
        if btn:
            for row in range(self.table.rowCount()):
                if self.table.cellWidget(row, 5) == btn:
                    self.table.removeRow(row)
                    break
        self._update_totals()

    def _on_return_type_changed(self) -> None:
        self.customer_combo.setEnabled(self.radio_account.isChecked())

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

    def _get_return_type(self) -> str:
        if self.radio_account.isChecked():
            return RETURN_TYPE_TO_ACCOUNT
        if self.radio_replacement.isChecked():
            return RETURN_TYPE_REPLACEMENT
        return RETURN_TYPE_CASH_REFUND

    def _on_save(self) -> None:
        return_type = self._get_return_type()
        if return_type == RETURN_TYPE_TO_ACCOUNT:
            customer_id = self.customer_combo.currentData()
            if not customer_id:
                QMessageBox.warning(
                    self, "تنبيه",
                    "يجب اختيار العميل عند الإرجاع لحساب العميل."
                )
                return

        items = []
        for row in range(self.table.rowCount()):
            cell0 = self.table.cellWidget(row, 0)
            cell1 = self.table.cellWidget(row, 1)
            qty_w = self.table.cellWidget(row, 2)
            price_w = self.table.cellWidget(row, 3)
            row_data = None
            item0 = self.table.item(row, 0)
            if item0:
                row_data = item0.data(Qt.ItemDataRole.UserRole)
            if cell0 and hasattr(cell0, "currentData"):
                product_id = cell0.currentData()
                unit_id = cell1.currentData() if cell1 and hasattr(cell1, "currentData") else None
            elif row_data:
                product_id = row_data.get("product_id")
                unit_id = row_data.get("unit_id")
            else:
                continue
            if not product_id or not unit_id:
                continue
            try:
                qty = int(qty_w.value()) if hasattr(qty_w, "value") else float(qty_w.text() or 0)
                price = float(price_w.text() or 0)
            except (ValueError, TypeError):
                continue
            if qty <= 0 or price < 0:
                continue
            item_dict = {
                "product_id": product_id,
                "unit_id": unit_id,
                "quantity": qty,
                "unit_price": price,
            }
            if row_data and row_data.get("batch_id"):
                item_dict["batch_id"] = row_data["batch_id"]
            items.append(item_dict)

        if not items:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال بند واحد على الأقل.")
            return

        try:
            SalesReturnService.create_sales_return(
                items=items,
                return_type=return_type,
                sales_invoice_id=self.invoice_combo.currentData(),
                customer_id=self.customer_combo.currentData() if return_type == RETURN_TYPE_TO_ACCOUNT else None,
                notes=self.notes_input.text().strip() or None,
            )
            self.accept()
        except SalesReturnServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))
