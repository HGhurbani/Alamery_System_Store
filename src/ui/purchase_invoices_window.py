"""
نافذة فواتير المشتريات
Purchase invoices window - Arabic RTL
"""
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QHeaderView,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.core.permissions import PermissionCode, has_permission
from src.models.purchase import PurchaseInvoice
from src.services.purchase_service import PurchaseService

if TYPE_CHECKING:
    from src.models.user import User

from src.ui.purchase_invoice_dialog import PurchaseInvoiceDialog
from src.ui.theme import SPACE_MD, SPACE_XL


class PurchaseInvoicesWindow(QMainWindow):
    """نافذة فواتير المشتريات."""

    def __init__(self, user: "User", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("فواتير المشتريات - بقالة العامري")
        self.setMinimumSize(900, 600)
        self.setup_ui()

    def setup_ui(self) -> None:
        central = QWidget()
        central.setStyleSheet("background-color: #f5f5f5;")
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(SPACE_MD)
        layout.setContentsMargins(SPACE_XL, SPACE_XL, SPACE_XL, SPACE_MD)

        actions = QHBoxLayout()
        actions.setSpacing(SPACE_MD)
        can_edit = has_permission(self.user, PermissionCode.PURCHASES_MANAGE)
        if can_edit:
            add_btn = QPushButton("فاتورة مشتريات جديدة")
            add_btn.clicked.connect(self._on_add)
            add_btn.setStyleSheet("background-color: #2d7d7d; color: white; font-weight: bold; border: none;")
            actions.addWidget(add_btn)
        refresh_btn = QPushButton("تحديث")
        refresh_btn.clicked.connect(self._load_invoices)
        actions.addWidget(refresh_btn)
        layout.addLayout(actions)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "رقم الفاتورة",
            "المورد",
            "الإجمالي",
            "طريقة الدفع",
            "التاريخ",
            "",
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setDefaultSectionSize(36)
        layout.addWidget(self.table)

        self._load_invoices()

    def _load_invoices(self) -> None:
        invoices = PurchaseService.get_all_invoices()
        self._populate_table(invoices)

    def _populate_table(self, invoices: list[PurchaseInvoice]) -> None:
        self.table.setRowCount(len(invoices))
        for row, inv in enumerate(invoices):
            inv_item = QTableWidgetItem(inv.invoice_number)
            inv_item.setData(Qt.ItemDataRole.UserRole, inv.id)
            self.table.setItem(row, 0, inv_item)
            supplier_name = inv.supplier.name if inv.supplier else ""
            self.table.setItem(row, 1, QTableWidgetItem(supplier_name))
            self.table.setItem(row, 2, QTableWidgetItem(str(inv.net_total)))
            pay_label = "نقدي" if inv.payment_method == "cash" else "آجل"
            self.table.setItem(row, 3, QTableWidgetItem(pay_label))
            date_str = str(inv.created_at.date()) if inv.created_at else ""
            self.table.setItem(row, 4, QTableWidgetItem(date_str))
            view_btn = QPushButton("عرض")
            view_btn.clicked.connect(lambda checked, i=inv: self._on_view(i))
            self.table.setCellWidget(row, 5, view_btn)

    def _on_add(self) -> None:
        dlg = PurchaseInvoiceDialog(parent=self)
        if dlg.exec():
            self._load_invoices()

    def _on_view(self, invoice: PurchaseInvoice) -> None:
        inv = PurchaseService.get_invoice(invoice.id)
        if not inv:
            QMessageBox.warning(self, "تنبيه", "الفاتورة غير موجودة.")
            return
        # عرض تفاصيل الفاتورة - يمكن توسيعه لاحقاً
        items_text = "\n".join(
            f"- {item.product.name_ar}: {item.quantity} {item.unit.name_ar} × {item.unit_price} = {item.total}"
            for item in inv.items
        )
        msg = f"فاتورة #{inv.invoice_number}\nالمورد: {inv.supplier.name}\nالإجمالي: {inv.net_total}\n\nالبنود:\n{items_text}"
        QMessageBox.information(self, "تفاصيل الفاتورة", msg)
