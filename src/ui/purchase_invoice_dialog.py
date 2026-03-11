"""
نافذة إنشاء فاتورة مشتريات
Purchase invoice creation dialog - Arabic RTL
"""
from datetime import date

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDateEdit,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHeaderView,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from src.services.product_service import ProductService
from src.services.purchase_service import PurchaseService, PurchaseServiceError
from src.services.supplier_service import SupplierService


class PurchaseInvoiceDialog(QDialog):
    """نافذة إنشاء فاتورة مشتريات."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("فاتورة مشتريات جديدة")
        self.setMinimumSize(750, 550)
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        form = QFormLayout()
        self.supplier_combo = QComboBox()
        self.supplier_combo.addItem("-- اختر المورد --", None)
        for s in SupplierService.search_suppliers():
            self.supplier_combo.addItem(s.name, s.id)
        form.addRow("المورد:*", self.supplier_combo)

        self.payment_combo = QComboBox()
        self.payment_combo.addItem("آجل (دين)", "debt")
        self.payment_combo.addItem("نقدي", "cash")
        form.addRow("طريقة الدفع:", self.payment_combo)

        self.discount_input = QLineEdit("0")
        form.addRow("الخصم:", self.discount_input)

        self.tax_input = QLineEdit("0")
        form.addRow("الضريبة:", self.tax_input)

        self.notes_input = QLineEdit()
        self.notes_input.setPlaceholderText("ملاحظات")
        form.addRow("ملاحظات:", self.notes_input)

        layout.addLayout(form)

        # جدول البنود
        items_group = QGroupBox("بنود الفاتورة")
        items_layout = QVBoxLayout(items_group)

        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "المنتج",
            "الوحدة",
            "الكمية",
            "سعر الوحدة",
            "له صلاحية",
            "تاريخ الصلاحية",
            "الإجمالي",
            "",
        ])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)

        add_btn = QPushButton("إضافة بند")
        add_btn.clicked.connect(self._add_row)
        items_layout.addWidget(self.table)
        items_layout.addWidget(add_btn)
        layout.addWidget(items_group)

        self.total_label = QLineEdit()
        self.total_label.setReadOnly(True)
        self.total_label.setStyleSheet("font-weight: bold; background: #f0f0f0;")
        form.addRow("الإجمالي:", self.total_label)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _add_row(self) -> None:
        row = self.table.rowCount()
        self.table.insertRow(row)

        product_combo = QComboBox()
        product_combo.addItem("-- اختر المنتج --", None)
        for p in ProductService.search_products():
            product_combo.addItem(p.name_ar, p.id)
        self.table.setCellWidget(row, 0, product_combo)

        unit_combo = QComboBox()
        for unit_id, unit_name in ProductService.get_units():
            unit_combo.addItem(unit_name, unit_id)
        self.table.setCellWidget(row, 1, unit_combo)

        qty_edit = QLineEdit("1")
        qty_edit.setPlaceholderText("الكمية")
        qty_edit.textChanged.connect(self._update_totals)
        self.table.setCellWidget(row, 2, qty_edit)

        price_edit = QLineEdit("0")
        price_edit.setPlaceholderText("سعر الوحدة")
        price_edit.textChanged.connect(self._update_totals)
        self.table.setCellWidget(row, 3, price_edit)

        expiry_check = QCheckBox()
        self.table.setCellWidget(row, 4, expiry_check)

        expiry_edit = QDateEdit()
        expiry_edit.setCalendarPopup(True)
        expiry_edit.setDate(date.today())
        self.table.setCellWidget(row, 5, expiry_edit)

        total_edit = QLineEdit()
        total_edit.setReadOnly(True)
        self.table.setCellWidget(row, 6, total_edit)

        del_btn = QPushButton("حذف")
        del_btn.clicked.connect(self._on_delete_row)
        self.table.setCellWidget(row, 7, del_btn)

    def _on_delete_row(self) -> None:
        btn = self.sender()
        if btn:
            for row in range(self.table.rowCount()):
                if self.table.cellWidget(row, 7) == btn:
                    self.table.removeRow(row)
                    break
        self._update_totals()

    def _update_totals(self) -> None:
        total = 0
        for row in range(self.table.rowCount()):
            qty_w = self.table.cellWidget(row, 2)
            price_w = self.table.cellWidget(row, 3)
            total_w = self.table.cellWidget(row, 6)
            if qty_w and price_w and total_w:
                try:
                    qty = float(qty_w.text() or 0)
                    price = float(price_w.text() or 0)
                    row_total = qty * price
                    total += row_total
                    total_w.setText(f"{row_total:.2f}")
                except ValueError:
                    total_w.setText("")
        self.total_label.setText(f"{total:.2f}")

    def _on_save(self) -> None:
        supplier_id = self.supplier_combo.currentData()
        if not supplier_id:
            QMessageBox.warning(self, "تنبيه", "يرجى اختيار المورد.")
            return

        items = []
        for row in range(self.table.rowCount()):
            product_combo = self.table.cellWidget(row, 0)
            unit_combo = self.table.cellWidget(row, 1)
            qty_edit = self.table.cellWidget(row, 2)
            price_edit = self.table.cellWidget(row, 3)
            expiry_check = self.table.cellWidget(row, 4)
            expiry_edit = self.table.cellWidget(row, 5)
            if not product_combo or not unit_combo:
                continue
            product_id = product_combo.currentData()
            unit_id = unit_combo.currentData()
            if not product_id or not unit_id:
                continue
            try:
                qty = float(qty_edit.text() or 0)
                price = float(price_edit.text() or 0)
            except ValueError:
                continue
            if qty <= 0 or price < 0:
                continue
            expiry = None
            if expiry_check and expiry_check.isChecked() and expiry_edit:
                expiry = expiry_edit.date().toPython()
            items.append({
                "product_id": product_id,
                "unit_id": unit_id,
                "quantity": qty,
                "unit_price": price,
                "expiry_date": expiry,
            })

        if not items:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال بند واحد على الأقل.")
            return

        try:
            discount = float(self.discount_input.text() or 0)
            tax = float(self.tax_input.text() or 0)
        except ValueError:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال أرقام صحيحة للخصم والضريبة.")
            return

        try:
            PurchaseService.create_purchase_invoice(
                supplier_id=supplier_id,
                payment_method=self.payment_combo.currentData(),
                items=items,
                discount=discount,
                tax=tax,
                notes=self.notes_input.text().strip() or None,
            )
            self.accept()
        except PurchaseServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))
