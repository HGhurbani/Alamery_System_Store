"""
نافذة نقطة البيع
POS cashier screen - optimized for speed, keyboard-first, low visual fatigue.
RTL Arabic. Barcode dominant. Totals prominent. Invoice actions one-click.
"""
from decimal import Decimal
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSizePolicy,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.services.customer_service import CustomerService
from src.services.print_service import invoice_to_receipt_data
from src.services.product_service import ProductService
from src.services.sales_service import SalesService, SalesServiceError
from src.services.shift_service import ShiftService

if TYPE_CHECKING:
    from src.models.user import User

from src.ui.open_shift_dialog import OpenShiftDialog
from src.ui.pos_styles import (
    BARCODE_STYLE,
    DEBT_BAR_STYLE,
    PAY_CASH_STYLE,
    PAY_DEBT_STYLE,
    TOTAL_STYLE,
    BG_MAIN,
    BG_CARD,
    BORDER,
)
from src.ui.receipt_print_dialog import ReceiptPrintDialog


class POSWindow(QMainWindow):
    """نافذة نقطة البيع - مصممة للسرعة والاستخدام اليومي."""

    def __init__(self, user: "User", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.user = user
        self.cart: list[dict] = []
        self.setWindowTitle("نقطة البيع - بقالة العامري")
        self.setMinimumSize(1100, 720)
        self._must_close_no_shift = False
        self.setup_ui()
        self._setup_shortcuts()
        self._ensure_shift()

    def _ensure_shift(self) -> None:
        shift = ShiftService.get_open_shift(self.user.id)
        if not shift:
            dlg = OpenShiftDialog(parent=self)
            if not dlg.exec():
                self._must_close_no_shift = True

    def showEvent(self, event) -> None:
        super().showEvent(event)
        if getattr(self, "_must_close_no_shift", False):
            self.close()
            return
        self.barcode_input.setFocus()

    def setup_ui(self) -> None:
        central = QWidget()
        central.setStyleSheet(f"background-color: {BG_MAIN};")
        central.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setCentralWidget(central)
        main = QVBoxLayout(central)
        main.setSpacing(0)
        main.setContentsMargins(16, 16, 16, 16)

        # ─── 1. BARCODE - dominant, full width, always first ─────────────────
        barcode_row = QHBoxLayout()
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("امسح الباركود أو اكتب للبحث...")
        self.barcode_input.returnPressed.connect(self._on_barcode_entered)
        self.barcode_input.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.barcode_input.setStyleSheet(BARCODE_STYLE)
        self.barcode_input.setClearButtonEnabled(True)
        barcode_row.addWidget(self.barcode_input)
        main.addLayout(barcode_row)

        main.addSpacing(16)

        # ─── 2. BODY: Search+Add | Cart+Total+Pay ───────────────────────────
        body = QHBoxLayout()
        body.setSpacing(20)

        # LEFT: Search + Unit + Qty + Add (compact)
        left = QVBoxLayout()
        left.setSpacing(12)

        search_label = QLabel("بحث بالاسم")
        search_label.setStyleSheet("font-weight: bold; font-size: 12px; color: #6b7280;")
        left.addWidget(search_label)
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("اكتب اسم المنتج...")
        self.search_input.textChanged.connect(self._on_search)
        self.search_input.returnPressed.connect(self._on_search_enter)
        self.search_input.setMinimumHeight(36)
        left.addWidget(self.search_input)

        self.search_results = QComboBox()
        self.search_results.setMinimumHeight(72)
        self.search_results.currentIndexChanged.connect(self._on_search_result_selected)
        self.search_results.activated.connect(self._on_search_result_activated)
        left.addWidget(self.search_results)

        unit_row = QHBoxLayout()
        unit_row.addWidget(QLabel("الوحدة:"))
        self.unit_combo = QComboBox()
        self.unit_combo.setMinimumWidth(140)
        self.unit_combo.setMinimumHeight(34)
        unit_row.addWidget(self.unit_combo)
        left.addLayout(unit_row)

        qty_row = QHBoxLayout()
        qty_row.addWidget(QLabel("الكمية:"))
        self.qty_input = QLineEdit("1")
        self.qty_input.setMaximumWidth(70)
        self.qty_input.setMinimumHeight(34)
        self.qty_input.returnPressed.connect(self._on_add_to_cart)
        qty_row.addWidget(self.qty_input)
        left.addLayout(qty_row)

        self.add_to_cart_btn = QPushButton("إضافة للسلة (Enter)")
        self.add_to_cart_btn.clicked.connect(self._on_add_to_cart)
        self.add_to_cart_btn.setAutoDefault(True)
        self.add_to_cart_btn.setDefault(True)
        self.add_to_cart_btn.setMinimumHeight(44)
        self.add_to_cart_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #2d7d7d;
                color: white;
                font-weight: bold;
                font-size: 14px;
                border: none;
                border-radius: 6px;
            }}
            QPushButton:hover {{ background-color: #246b6b; }}
        """)
        left.addWidget(self.add_to_cart_btn)

        left_widget = QWidget()
        left_widget.setMaximumWidth(280)
        left_widget.setLayout(left)
        body.addWidget(left_widget)

        # RIGHT: Cart + Total + Pay (dominant)
        right = QVBoxLayout()
        right.setSpacing(12)

        cart_header = QHBoxLayout()
        cart_header.addWidget(QLabel("السلة"))
        hint = QLabel("Delete لحذف المحدد")
        hint.setStyleSheet("font-size: 11px; color: #6b7280;")
        cart_header.addWidget(hint)
        cart_header.addStretch()
        right.addLayout(cart_header)

        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(5)
        self.cart_table.setHorizontalHeaderLabels(["المنتج", "الوحدة", "الكمية", "السعر", "الإجمالي"])
        self.cart_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.cart_table.verticalHeader().setDefaultSectionSize(38)
        self.cart_table.setAlternatingRowColors(True)
        self.cart_table.setStyleSheet(f"""
            QTableWidget {{
                background-color: {BG_CARD};
                border: 1px solid {BORDER};
                border-radius: 8px;
                gridline-color: #e5e7eb;
            }}
            QHeaderView::section {{
                background-color: #f9fafb;
                padding: 10px 12px;
                font-weight: bold;
                font-size: 12px;
                border: none;
                border-bottom: 2px solid {BORDER};
            }}
        """)
        self.cart_table.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        right.addWidget(self.cart_table)

        # Total bar - highly visible
        total_frame = QFrame()
        total_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {BG_CARD};
                border: 1px solid {BORDER};
                border-radius: 8px;
                padding: 4px;
            }}
        """)
        total_layout = QHBoxLayout(total_frame)
        total_layout.setContentsMargins(16, 12, 16, 12)
        self.total_label = QLabel("الإجمالي: 0")
        self.total_label.setStyleSheet(TOTAL_STYLE)
        total_layout.addWidget(self.total_label)
        total_layout.addStretch()
        right.addWidget(total_frame)

        # Pay buttons - prominent, one-click
        pay_row = QHBoxLayout()
        pay_row.setSpacing(12)
        self.payment_cash_btn = QPushButton("نقدي (F1)")
        self.payment_cash_btn.clicked.connect(lambda: self._on_pay("cash"))
        self.payment_cash_btn.setStyleSheet(PAY_CASH_STYLE)
        self.payment_cash_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        pay_row.addWidget(self.payment_cash_btn)

        self.payment_debt_btn = QPushButton("آجل - عميل (F2)")
        self.payment_debt_btn.clicked.connect(lambda: self._on_pay("debt"))
        self.payment_debt_btn.setStyleSheet(PAY_DEBT_STYLE)
        self.payment_debt_btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        pay_row.addWidget(self.payment_debt_btn)
        right.addLayout(pay_row)

        # Customer - compact, debt info obvious when selected
        customer_row = QHBoxLayout()
        customer_row.addWidget(QLabel("العميل (للآجل):"))
        self.customer_combo = QComboBox()
        self._refresh_customers()
        self.customer_combo.currentIndexChanged.connect(self._on_customer_changed)
        self.customer_combo.setMinimumHeight(36)
        customer_row.addWidget(self.customer_combo, 1)
        right.addLayout(customer_row)

        self.customer_balance_label = QLabel("")
        self.customer_balance_label.setWordWrap(True)
        self.customer_balance_label.setVisible(False)
        right.addWidget(self.customer_balance_label)

        right_widget = QWidget()
        right_widget.setLayout(right)
        right_widget.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        body.addWidget(right_widget, 1)

        main.addLayout(body)

    def _setup_shortcuts(self) -> None:
        QShortcut(QKeySequence("F1"), self, self.payment_cash_btn.click)
        QShortcut(QKeySequence("F2"), self, self.payment_debt_btn.click)
        QShortcut(QKeySequence("Delete"), self, self._on_remove_from_cart)

    def _on_barcode_entered(self) -> None:
        text = self.barcode_input.text().strip()
        if not text:
            return
        # Try barcode first
        product, unit_id, price = SalesService.find_by_barcode(text)
        if product:
            stock = SalesService.get_available_stock(product.id, unit_id)
            if stock <= 0:
                QMessageBox.warning(self, "تنبيه", "المنتج غير متوفر في المخزون.")
            else:
                self._add_cart_item(product.id, product.name_ar, unit_id, Decimal("1"), price)
            self.barcode_input.clear()
            self.barcode_input.setFocus()
            return
        # Fallback: treat as search
        self.search_input.setText(text)
        self.search_input.setFocus()
        self._on_search()
        self.barcode_input.clear()

    def _on_search(self) -> None:
        q = self.search_input.text().strip()
        self.search_results.clear()
        self.search_results.addItem("-- اختر منتج --", None)
        if len(q) < 2:
            return
        products = ProductService.search_products(query=q)
        for p in products[:20]:
            unit_name = p.base_unit.name_ar if p.base_unit else ""
            self.search_results.addItem(
                f"{p.name_ar} - {p.sale_price} ({unit_name})",
                {"product": p, "unit_id": p.base_unit_id, "price": p.sale_price},
            )
        if len(products) == 1:
            self.search_results.setCurrentIndex(1)

    def _on_search_enter(self) -> None:
        data = self.search_results.currentData()
        if data:
            self._add_from_search_result(data, Decimal("1"))
            self.search_input.clear()
            self.search_results.setCurrentIndex(0)
            self.barcode_input.setFocus()
        else:
            self._on_add_to_cart()

    def _on_search_result_activated(self, _index: int) -> None:
        data = self.search_results.currentData()
        if data:
            self._add_from_search_result(data, Decimal("1"))
            self.search_input.clear()
            self.search_results.setCurrentIndex(0)
            self.barcode_input.setFocus()

    def _on_search_result_selected(self) -> None:
        data = self.search_results.currentData()
        if not data:
            self.unit_combo.clear()
            return
        p = data["product"]
        self._populate_units(p, data["unit_id"], data["price"])

    def _add_from_search_result(self, data: dict, qty: Decimal) -> None:
        p = data["product"]
        unit_id = data["unit_id"]
        price = Decimal(str(data["price"]))
        stock = SalesService.get_available_stock(p.id, unit_id)
        if stock < qty:
            QMessageBox.warning(self, "تنبيه", f"الكمية المتاحة: {stock}")
            return
        self._add_cart_item(p.id, p.name_ar, unit_id, qty, price)

    def _populate_units(self, product, unit_id: int, price: Decimal) -> None:
        self.unit_combo.clear()
        self.unit_combo.setProperty("product_id", product.id)
        self.unit_combo.setProperty("product_name", product.name_ar)
        base_unit = product.base_unit
        self.unit_combo.addItem(
            f"{base_unit.name_ar} - {price}",
            {"unit_id": base_unit.id, "price": float(price)},
        )
        for pu in product.units or []:
            u = pu.unit
            if u:
                self.unit_combo.addItem(
                    f"{u.name_ar} - {pu.sale_price}",
                    {"unit_id": u.id, "price": float(pu.sale_price)},
                )
        self.unit_combo.setCurrentIndex(0)

    def _on_add_to_cart(self) -> None:
        data = self.unit_combo.currentData()
        if not data:
            QMessageBox.warning(self, "تنبيه", "اختر منتجاً أولاً.")
            return
        product_id = self.unit_combo.property("product_id")
        product_name = self.unit_combo.property("product_name")
        if not product_id:
            return
        try:
            qty = Decimal(self.qty_input.text() or "1")
        except Exception:
            qty = Decimal("1")
        if qty <= 0:
            QMessageBox.warning(self, "تنبيه", "أدخل كمية صحيحة.")
            return
        unit_id = data["unit_id"]
        price = Decimal(str(data["price"]))
        stock = SalesService.get_available_stock(product_id, unit_id)
        if stock < qty:
            QMessageBox.warning(self, "تنبيه", f"الكمية المتاحة: {stock}")
            return
        self._add_cart_item(product_id, product_name, unit_id, qty, price)
        self.qty_input.setText("1")
        self.search_input.clear()
        self.search_results.setCurrentIndex(0)
        self.barcode_input.setFocus()

    def _add_cart_item(
        self,
        product_id: int,
        product_name: str,
        unit_id: int,
        quantity: Decimal,
        unit_price: Decimal,
    ) -> None:
        unit_name = ""
        for uid, uname in ProductService.get_units():
            if uid == unit_id:
                unit_name = uname
                break
        for i, item in enumerate(self.cart):
            if item["product_id"] == product_id and item["unit_id"] == unit_id:
                self.cart[i]["quantity"] += quantity
                self._refresh_cart_table()
                return
        self.cart.append({
            "product_id": product_id,
            "product_name": product_name,
            "unit_id": unit_id,
            "unit_name": unit_name,
            "quantity": quantity,
            "unit_price": unit_price,
        })
        self._refresh_cart_table()

    def _refresh_cart_table(self) -> None:
        self.cart_table.setRowCount(len(self.cart))
        total = Decimal("0")
        for row, item in enumerate(self.cart):
            self.cart_table.setItem(row, 0, QTableWidgetItem(item["product_name"]))
            self.cart_table.setItem(row, 1, QTableWidgetItem(item["unit_name"]))
            self.cart_table.setItem(row, 2, QTableWidgetItem(str(item["quantity"])))
            self.cart_table.setItem(row, 3, QTableWidgetItem(str(item["unit_price"])))
            row_total = item["quantity"] * item["unit_price"]
            total += row_total
            self.cart_table.setItem(row, 4, QTableWidgetItem(str(row_total)))
        self.total_label.setText(f"الإجمالي: {total}")

    def _on_remove_from_cart(self) -> None:
        row = self.cart_table.currentRow()
        if row >= 0 and row < len(self.cart):
            self.cart.pop(row)
            self._refresh_cart_table()
        self.barcode_input.setFocus()

    def _refresh_customers(self) -> None:
        self.customer_combo.clear()
        self.customer_combo.addItem("-- اختر العميل --", None)
        for c in CustomerService.search_customers():
            self.customer_combo.addItem(f"{c.name} (رصيد: {c.debt_balance})", c.id)

    def _on_customer_changed(self) -> None:
        customer_id = self.customer_combo.currentData()
        self.customer_balance_label.setText("")
        self.customer_balance_label.setVisible(False)
        if not customer_id:
            return
        customer = CustomerService.get_customer(customer_id)
        if customer and float(customer.debt_balance or 0) != 0:
            self.customer_balance_label.setText(f"رصيد العميل الحالي: {customer.debt_balance}")
            self.customer_balance_label.setStyleSheet(DEBT_BAR_STYLE)
            self.customer_balance_label.setVisible(True)

    def _on_pay(self, payment_method: str) -> None:
        if not self.cart:
            QMessageBox.warning(self, "تنبيه", "السلة فارغة.")
            self.barcode_input.setFocus()
            return
        if payment_method == "debt":
            customer_id = self.customer_combo.currentData()
            if not customer_id:
                QMessageBox.warning(self, "تنبيه", "اختر عميلاً للمبيع الآجل.")
                return
            customer = CustomerService.get_customer(customer_id)
            if customer:
                net_total = sum(item["quantity"] * item["unit_price"] for item in self.cart)
                exceeds, msg = CustomerService.check_credit_limit(customer_id, net_total)
                if exceeds:
                    reply = QMessageBox.question(
                        self, "تحذير", f"{msg}\n\nهل تريد المتابعة؟",
                        QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                        QMessageBox.StandardButton.No,
                    )
                    if reply != QMessageBox.StandardButton.Yes:
                        return
        else:
            customer_id = None

        items = [
            {"product_id": i["product_id"], "unit_id": i["unit_id"], "quantity": i["quantity"], "unit_price": i["unit_price"]}
            for i in self.cart
        ]

        try:
            invoice = SalesService.create_sale(items=items, payment_method=payment_method, customer_id=customer_id)
            invoice = SalesService.get_invoice(invoice.id)
            reply = QMessageBox.question(
                self, "تم",
                f"تم حفظ الفاتورة #{invoice.invoice_number}\nالإجمالي: {invoice.net_total}\n\nطباعة الإيصال؟",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes,
            )
            self.cart.clear()
            self._refresh_cart_table()
            self.barcode_input.setFocus()
            if reply == QMessageBox.StandardButton.Yes and invoice:
                receipt_data = invoice_to_receipt_data(invoice)
                ReceiptPrintDialog(receipt_data, parent=self).exec()
        except SalesServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))
            self.barcode_input.setFocus()
