"""
نافذة إضافة/تعديل منتج
Product add/edit dialog - Arabic RTL
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QVBoxLayout,
    QWidget,
)

from src.models.product import Product
from src.services.product_service import ProductService, ProductServiceError


class ProductUnitsTable(QWidget):
    """جدول الوحدات الإضافية للمنتج."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.units: list[dict] = []
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "الوحدة",
            "نسبة التحويل",
            "سعر الشراء",
            "سعر البيع",
            "",
        ])
        self.table.horizontalHeader().setStretchLastSection(False)
        layout.addWidget(self.table)

        add_btn = QPushButton("إضافة وحدة")
        add_btn.clicked.connect(self._add_row)
        layout.addWidget(add_btn)

    def _add_row(self) -> None:
        row = self.table.rowCount()
        self.table.insertRow(row)
        unit_combo = QComboBox()
        for unit_id, unit_name in ProductService.get_units():
            unit_combo.addItem(unit_name, unit_id)
        self.table.setCellWidget(row, 0, unit_combo)
        self.table.setCellWidget(row, 1, QLineEdit())
        self.table.cellWidget(row, 1).setPlaceholderText("مثال: 24")
        self.table.setCellWidget(row, 2, QLineEdit())
        self.table.cellWidget(row, 2).setPlaceholderText("0")
        self.table.setCellWidget(row, 3, QLineEdit())
        self.table.cellWidget(row, 3).setPlaceholderText("0")
        del_btn = QPushButton("حذف")
        del_btn.clicked.connect(lambda checked, r=row: self._remove_row(r))
        self.table.setCellWidget(row, 4, del_btn)

    def _remove_row(self, row: int) -> None:
        self.table.removeRow(row)

    def set_units_data(self, units: list[dict], unit_options: list) -> None:
        """ملء الجدول من بيانات الوحدات."""
        self.table.setRowCount(0)
        for u in units:
            row = self.table.rowCount()
            self.table.insertRow(row)
            unit_combo = QComboBox()
            for unit_id, unit_name in unit_options:
                unit_combo.addItem(unit_name, unit_id)
            idx = unit_combo.findData(u["unit_id"])
            if idx >= 0:
                unit_combo.setCurrentIndex(idx)
            self.table.setCellWidget(row, 0, unit_combo)
            ratio_edit = QLineEdit(str(u.get("ratio_to_base", 1)))
            self.table.setCellWidget(row, 1, ratio_edit)
            purchase_edit = QLineEdit(str(u.get("purchase_price", 0)))
            self.table.setCellWidget(row, 2, purchase_edit)
            sale_edit = QLineEdit(str(u.get("sale_price", 0)))
            self.table.setCellWidget(row, 3, sale_edit)
            del_btn = QPushButton("حذف")
            del_btn.clicked.connect(lambda checked, r=row: self._remove_row(r))
            self.table.setCellWidget(row, 4, del_btn)

    def get_units_data(self) -> list[dict]:
        """استخراج بيانات الوحدات من الجدول."""
        result = []
        for row in range(self.table.rowCount()):
            unit_combo = self.table.cellWidget(row, 0)
            if not unit_combo:
                continue
            unit_id = unit_combo.currentData()
            ratio_edit = self.table.cellWidget(row, 1)
            purchase_edit = self.table.cellWidget(row, 2)
            sale_edit = self.table.cellWidget(row, 3)
            if not unit_id:
                continue
            try:
                ratio = float(ratio_edit.text() or 1)
                purchase = float(purchase_edit.text() or 0)
                sale = float(sale_edit.text() or 0)
                if ratio <= 0:
                    continue
                result.append({
                    "unit_id": unit_id,
                    "ratio_to_base": ratio,
                    "purchase_price": purchase,
                    "sale_price": sale,
                })
            except ValueError:
                continue
        return result


class ProductDialog(QDialog):
    """نافذة إضافة أو تعديل منتج."""

    def __init__(self, product: Product | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.product = product
        self.setWindowTitle("تعديل منتج" if product else "إضافة منتج")
        self.setMinimumWidth(500)
        self.setup_ui()
        if product:
            self._load_product()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        # البيانات الأساسية
        form = QFormLayout()
        self.name_ar_input = QLineEdit()
        self.name_ar_input.setPlaceholderText("اسم المنتج بالعربية")
        form.addRow("الاسم (عربي):*", self.name_ar_input)

        self.name_en_input = QLineEdit()
        self.name_en_input.setPlaceholderText("اختياري")
        form.addRow("الاسم (إنجليزي):", self.name_en_input)

        self.category_combo = QComboBox()
        self.category_combo.addItem("-- بدون تصنيف --", None)
        for cat_id, cat_name in ProductService.get_categories():
            self.category_combo.addItem(cat_name, cat_id)
        form.addRow("التصنيف:", self.category_combo)

        self.base_unit_combo = QComboBox()
        for unit_id, unit_name in ProductService.get_units():
            self.base_unit_combo.addItem(unit_name, unit_id)
        form.addRow("الوحدة الأساسية:*", self.base_unit_combo)

        self.purchase_price_input = QLineEdit()
        self.purchase_price_input.setPlaceholderText("0")
        form.addRow("سعر الشراء:*", self.purchase_price_input)

        self.sale_price_input = QLineEdit()
        self.sale_price_input.setPlaceholderText("0")
        form.addRow("سعر البيع:*", self.sale_price_input)

        self.min_stock_input = QLineEdit("0")
        form.addRow("الحد الأدنى للمخزون:", self.min_stock_input)

        self.is_expiry_tracked_check = QCheckBox("تتبع تاريخ الصلاحية")
        form.addRow("", self.is_expiry_tracked_check)

        if self.product:
            self.is_active_check = QCheckBox("المنتج نشط")
            self.is_active_check.setChecked(True)
            form.addRow("", self.is_active_check)

        layout.addLayout(form)

        # الباركودات
        barcode_group = QGroupBox("الباركودات")
        barcode_layout = QVBoxLayout(barcode_group)
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("أدخل الباركود ثم اضغط إضافة")
        barcode_layout.addWidget(self.barcode_input)
        barcode_row = QHBoxLayout()
        add_barcode_btn = QPushButton("إضافة باركود")
        add_barcode_btn.clicked.connect(self._add_barcode)
        self.barcode_list = QLabel("")
        barcode_row.addWidget(add_barcode_btn)
        barcode_row.addWidget(self.barcode_list)
        barcode_layout.addLayout(barcode_row)
        layout.addWidget(barcode_group)
        self._barcodes: list[str] = []

        # الوحدات الإضافية
        units_group = QGroupBox("وحدات إضافية (علبة، كرتونة، إلخ)")
        units_layout = QVBoxLayout(units_group)
        self.units_table = ProductUnitsTable()
        units_layout.addWidget(self.units_table)
        layout.addWidget(units_group)

        # الملاحظات
        self.notes_input = QLineEdit()
        self.notes_input.setPlaceholderText("ملاحظات اختيارية")
        form.addRow("ملاحظات:", self.notes_input)

        # أزرار
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _add_barcode(self) -> None:
        b = self.barcode_input.text().strip()
        if not b:
            return
        if b in self._barcodes:
            QMessageBox.warning(self, "تنبيه", "الباركود مكرر.")
            return
        self._barcodes.append(b)
        self.barcode_input.clear()
        self._update_barcode_label()

    def _remove_barcode(self, barcode: str) -> None:
        if barcode in self._barcodes:
            self._barcodes.remove(barcode)
            self._update_barcode_label()

    def _update_barcode_label(self) -> None:
        self.barcode_list.setText(", ".join(self._barcodes) if self._barcodes else "(لا يوجد)")

    def _load_product(self) -> None:
        if not self.product:
            return
        p = self.product
        self.name_ar_input.setText(p.name_ar or "")
        self.name_en_input.setText(p.name_en or "")
        idx = self.category_combo.findData(p.category_id)
        if idx >= 0:
            self.category_combo.setCurrentIndex(idx)
        idx = self.base_unit_combo.findData(p.base_unit_id)
        if idx >= 0:
            self.base_unit_combo.setCurrentIndex(idx)
        self.purchase_price_input.setText(str(p.purchase_price))
        self.sale_price_input.setText(str(p.sale_price))
        self.min_stock_input.setText(str(p.min_stock))
        self.is_expiry_tracked_check.setChecked(p.is_expiry_tracked)
        if hasattr(self, "is_active_check"):
            self.is_active_check.setChecked(p.is_active)
        self._barcodes = [pb.barcode for pb in p.barcodes]
        self._update_barcode_label()
        units_data = [
            {
                "unit_id": pu.unit_id,
                "ratio_to_base": float(pu.ratio_to_base),
                "purchase_price": float(pu.purchase_price),
                "sale_price": float(pu.sale_price),
            }
            for pu in p.units
        ]
        self.units_table.set_units_data(units_data, ProductService.get_units())

    def _on_save(self) -> None:
        name_ar = self.name_ar_input.text().strip()
        if not name_ar:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال اسم المنتج بالعربية.")
            return

        base_unit_id = self.base_unit_combo.currentData()
        if not base_unit_id:
            QMessageBox.warning(self, "تنبيه", "يرجى اختيار الوحدة الأساسية.")
            return

        try:
            purchase = float(self.purchase_price_input.text() or 0)
            sale = float(self.sale_price_input.text() or 0)
            min_stock = float(self.min_stock_input.text() or 0)
        except ValueError:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال أرقام صحيحة للأسعار.")
            return

        if purchase < 0 or sale < 0:
            QMessageBox.warning(self, "تنبيه", "لا يمكن أن تكون الأسعار سالبة.")
            return

        category_id = self.category_combo.currentData()
        units_data = self.units_table.get_units_data()

        try:
            if self.product:
                ProductService.update_product(
                    product_id=self.product.id,
                    name_ar=name_ar,
                    name_en=self.name_en_input.text().strip() or None,
                    category_id=category_id,
                    base_unit_id=base_unit_id,
                    purchase_price=purchase,
                    sale_price=sale,
                    min_stock=min_stock,
                    is_active=self.is_active_check.isChecked() if self.product else True,
                    is_expiry_tracked=self.is_expiry_tracked_check.isChecked(),
                    notes=self.notes_input.text().strip() or None,
                    barcodes=self._barcodes,
                    units=units_data,
                )
            else:
                ProductService.create_product(
                    name_ar=name_ar,
                    name_en=self.name_en_input.text().strip() or None,
                    category_id=category_id,
                    base_unit_id=base_unit_id,
                    purchase_price=purchase,
                    sale_price=sale,
                    min_stock=min_stock,
                    is_expiry_tracked=self.is_expiry_tracked_check.isChecked(),
                    notes=self.notes_input.text().strip() or None,
                    barcodes=self._barcodes,
                    units=units_data,
                )
            self.accept()
        except ProductServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))
