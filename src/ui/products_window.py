"""
نافذة إدارة المنتجات
Products management window - Arabic RTL, consistent layout
"""
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QHBoxLayout,
    QHeaderView,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.core.permissions import PermissionCode, has_permission
from src.ui.theme import SPACE_LG, SPACE_MD, SPACE_XL
from src.models.product import Product
from src.services.product_service import ProductService, ProductServiceError

if TYPE_CHECKING:
    from src.models.user import User

from src.ui.product_dialog import ProductDialog


class ProductsWindow(QMainWindow):
    """نافذة إدارة المنتجات."""

    def __init__(self, user: "User", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("إدارة المنتجات - بقالة العامري")
        self.setMinimumSize(900, 600)
        self.setup_ui()

    def setup_ui(self) -> None:
        central = QWidget()
        central.setStyleSheet("background-color: #f5f5f5;")
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(SPACE_MD)
        layout.setContentsMargins(SPACE_XL, SPACE_XL, SPACE_XL, SPACE_MD)

        # شريط البحث والفلاتر
        toolbar = QHBoxLayout()
        toolbar.setSpacing(SPACE_MD)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("بحث بالاسم أو الباركود...")
        self.search_input.setMinimumWidth(220)
        self.search_input.textChanged.connect(self._on_search)
        toolbar.addWidget(self.search_input)

        self.category_combo = QComboBox()
        self.category_combo.addItem("-- جميع التصنيفات --", None)
        for cat_id, cat_name in ProductService.get_categories():
            self.category_combo.addItem(cat_name, cat_id)
        self.category_combo.currentIndexChanged.connect(self._on_search)
        toolbar.addWidget(self.category_combo)

        self.include_inactive_check = QCheckBox("عرض المعطلة")
        self.include_inactive_check.stateChanged.connect(self._on_search)
        toolbar.addWidget(self.include_inactive_check)

        self.refresh_btn = QPushButton("تحديث")
        self.refresh_btn.clicked.connect(self._load_products)
        toolbar.addWidget(self.refresh_btn)

        layout.addLayout(toolbar)

        # أزرار الإجراءات
        actions = QHBoxLayout()
        actions.setSpacing(SPACE_MD)
        can_edit = has_permission(self.user, PermissionCode.INVENTORY_EDIT)
        if can_edit:
            add_btn = QPushButton("إضافة منتج")
            add_btn.clicked.connect(self._on_add)
            add_btn.setStyleSheet("background-color: #2d7d7d; color: white; font-weight: bold; border: none;")
            actions.addWidget(add_btn)
            delete_btn = QPushButton("تعطيل المنتج المحدد")
            delete_btn.clicked.connect(self._on_delete)
            actions.addWidget(delete_btn)
        layout.addLayout(actions)

        # جدول المنتجات
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "الاسم",
            "التصنيف",
            "الوحدة",
            "سعر الشراء",
            "سعر البيع",
            "الباركود",
            "تتبع الصلاحية",
            "",
        ])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setDefaultSectionSize(36)
        layout.addWidget(self.table)

        self._load_products()

    def _load_products(self) -> None:
        query = self.search_input.text().strip()
        category_id = self.category_combo.currentData()
        include_inactive = self.include_inactive_check.isChecked()
        products = ProductService.search_products(
            query=query,
            category_id=category_id,
            include_inactive=include_inactive,
        )
        self._populate_table(products)

    def _on_search(self) -> None:
        self._load_products()

    def _populate_table(self, products: list[Product]) -> None:
        self.table.setRowCount(len(products))
        can_edit = has_permission(self.user, PermissionCode.INVENTORY_EDIT)
        for row, p in enumerate(products):
            name_item = QTableWidgetItem(p.name_ar)
            name_item.setData(Qt.ItemDataRole.UserRole, p.id)
            self.table.setItem(row, 0, name_item)
            cat = p.category.name_ar if p.category else ""
            self.table.setItem(row, 1, QTableWidgetItem(cat))
            self.table.setItem(row, 2, QTableWidgetItem(p.base_unit.name_ar if p.base_unit else ""))
            self.table.setItem(row, 3, QTableWidgetItem(str(p.purchase_price)))
            self.table.setItem(row, 4, QTableWidgetItem(str(p.sale_price)))
            barcodes = ", ".join(pb.barcode for pb in p.barcodes) if p.barcodes else ""
            self.table.setItem(row, 5, QTableWidgetItem(barcodes))
            self.table.setItem(row, 6, QTableWidgetItem("نعم" if p.is_expiry_tracked else "لا"))
            if can_edit:
                edit_btn = QPushButton("تعديل")
                edit_btn.clicked.connect(lambda checked, prod=p: self._on_edit(prod))
                self.table.setCellWidget(row, 7, edit_btn)
            else:
                self.table.setItem(row, 7, QTableWidgetItem(""))

        if not can_edit:
            self.table.setColumnCount(7)

    def _on_add(self) -> None:
        dlg = ProductDialog(product=None, parent=self)
        if dlg.exec():
            self._load_products()

    def _on_edit(self, product: Product) -> None:
        # إعادة جلب المنتج للحصول على أحدث البيانات
        p = ProductService.get_product(product.id)
        if not p:
            QMessageBox.warning(self, "تنبيه", "المنتج غير موجود.")
            return
        dlg = ProductDialog(product=p, parent=self)
        if dlg.exec():
            self._load_products()

    def _on_delete(self) -> None:
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "تنبيه", "يرجى اختيار منتج.")
            return
        name_item = self.table.item(row, 0)
        if not name_item:
            return
        product_id = name_item.data(Qt.ItemDataRole.UserRole)
        if not product_id:
            QMessageBox.warning(self, "تنبيه", "المنتج غير موجود.")
            return
        prod = ProductService.get_product(product_id)
        if not prod:
            QMessageBox.warning(self, "تنبيه", "المنتج غير موجود.")
            return
        if QMessageBox.question(
            self,
            "تأكيد",
            f"هل تريد تعطيل المنتج «{prod.name_ar}»؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        ) != QMessageBox.StandardButton.Yes:
            return
        try:
            ProductService.delete_product(prod.id)
            self._load_products()
        except ProductServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))
