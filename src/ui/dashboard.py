"""
لوحة التحكم الرئيسية
Main dashboard shell - Arabic RTL, permission-based UI, modern card layout
"""
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QLabel,
    QMainWindow,
    QMenuBar,
    QMessageBox,
    QPushButton,
    QStatusBar,
    QWidget,
)

from src.core.permissions import (
    PermissionCode,
    can_manage_settings,
    can_view_profit_reports,
    has_permission,
)

if TYPE_CHECKING:
    from src.models.user import User

from src.ui.backup_window import BackupWindow
from src.ui.customers_window import CustomersWindow
from src.ui.expenses_window import ExpensesWindow
from src.ui.pos_window import POSWindow
from src.ui.reports_window import ReportsWindow
from src.ui.products_window import ProductsWindow
from src.ui.purchase_invoices_window import PurchaseInvoicesWindow
from src.ui.returns_window import ReturnsWindow
from src.ui.shifts_window import ShiftsWindow
from src.ui.settings_window import SettingsWindow
from src.ui.suppliers_window import SuppliersWindow
from src.ui.theme import (
    COLOR_BORDER,
    COLOR_BORDER_FOCUS,
    COLOR_BG_CARD,
    FONT_SIZE_TITLE,
    SPACE_LG,
    SPACE_MD,
    SPACE_XL,
)


class Dashboard(QMainWindow):
    """لوحة التحكم الرئيسية - واجهة حسب الصلاحيات."""

    def __init__(self, user: "User", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("بقالة العامري - لوحة التحكم")
        self.setMinimumSize(900, 600)
        self.setup_ui()

    def setup_ui(self) -> None:
        """إعداد واجهة المستخدم."""
        # شريط القوائم
        menubar = self.menuBar()
        file_menu = menubar.addMenu("الملف")
        file_menu.addAction("إغلاق", self.close)

        # قائمة التقارير - حسب الصلاحية
        reports_menu = menubar.addMenu("التقارير")
        if has_permission(self.user, PermissionCode.REPORTS_VIEW):
            reports_menu.addAction("تقارير المبيعات", self._on_reports_sales)
        if can_view_profit_reports(self.user):
            reports_menu.addAction("تقارير الأرباح", self._on_reports_profit)

        # قائمة الإعدادات - للمالك فقط
        if can_manage_settings(self.user):
            settings_menu = menubar.addMenu("الإعدادات")
            settings_menu.addAction("إعدادات النظام", self._on_settings)
        if has_permission(self.user, PermissionCode.BACKUP_MANAGE):
            backup_menu = menubar.addMenu("النسخ الاحتياطية")
            backup_menu.addAction("إدارة النسخ الاحتياطية", self._on_backup)

        # المحتوى الرئيسي
        central = QWidget()
        central.setStyleSheet(f"background-color: #f5f5f5;")
        self.setCentralWidget(central)
        layout = QGridLayout(central)
        layout.setSpacing(SPACE_LG)
        layout.setContentsMargins(SPACE_XL, SPACE_XL, SPACE_XL, SPACE_MD)

        # منطقة الترحيب
        welcome = QLabel(f"مرحباً، {self.user.full_name}")
        welcome.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome.setStyleSheet(f"""
            font-size: {FONT_SIZE_TITLE}px;
            font-weight: bold;
            color: #2c3e50;
            padding: {SPACE_XL}px;
        """)
        layout.addWidget(welcome, 0, 0)

        # بطاقات الوحدات - إخفاء حسب الصلاحية
        modules_frame = QFrame()
        modules_frame.setStyleSheet(f"""
            QFrame {{
                background-color: transparent;
            }}
        """)
        modules_layout = QGridLayout(modules_frame)
        modules_layout.setSpacing(SPACE_MD)

        module_config = [
            ("المبيعات", PermissionCode.POS_SALE, self._on_pos),
            ("المخزون / المنتجات", PermissionCode.INVENTORY_VIEW, self._on_products),
            ("ديون العملاء", PermissionCode.CUSTOMERS_MANAGE, self._on_customers),
            ("الموردون", PermissionCode.SUPPLIERS_MANAGE, self._on_suppliers),
            ("المشتريات", PermissionCode.PURCHASES_MANAGE, self._on_purchases),
            ("المرتجعات", PermissionCode.POS_RETURN, self._on_returns),
            ("المصروفات", PermissionCode.EXPENSES_MANAGE, self._on_expenses),
            ("ورديات الكاشير", PermissionCode.SHIFTS_MANAGE, self._on_shifts),
            ("التقارير", PermissionCode.REPORTS_VIEW, self._on_reports),
        ]

        visible_modules = [
            (label, perm, handler)
            for label, perm, handler in module_config
            if has_permission(self.user, perm)
        ]

        for i, (label, _, handler) in enumerate(visible_modules):
            card = QPushButton(label)
            card.setMinimumSize(140, 90)
            card.setCursor(Qt.CursorShape.PointingHandCursor)
            card.setStyleSheet(f"""
                QPushButton {{
                    background-color: {COLOR_BG_CARD};
                    color: #2c3e50;
                    border: 1px solid {COLOR_BORDER};
                    border-radius: 8px;
                    padding: {SPACE_LG}px;
                    font-size: 14px;
                    font-weight: bold;
                    text-align: center;
                }}
                QPushButton:hover {{
                    background-color: #f0f7f7;
                    border-color: {COLOR_BORDER_FOCUS};
                }}
                QPushButton:pressed {{
                    background-color: #e8f0f0;
                }}
            """)
            if handler:
                card.clicked.connect(handler)
            modules_layout.addWidget(card, i // 3, i % 3)

        layout.addWidget(modules_frame, 1, 0)

        # شريط الحالة - عرض الدور
        status = QStatusBar()
        role_name = self.user.role.name_ar if self.user.role else "مستخدم"
        status.showMessage(f"جاهز | {self.user.full_name} ({role_name})")
        self.setStatusBar(status)

    def _on_reports_sales(self) -> None:
        """فتح التقارير."""
        win = ReportsWindow(user=self.user, parent=self)
        win.show()
        win.raise_()
        win.activateWindow()

    def _on_reports_profit(self) -> None:
        """فتح التقارير (تشمل الأرباح للمالك)."""
        win = ReportsWindow(user=self.user, parent=self)
        win.show()
        win.raise_()
        win.activateWindow()

    def _on_reports(self) -> None:
        """فتح نافذة التقارير."""
        win = ReportsWindow(user=self.user, parent=self)
        win.show()
        win.raise_()
        win.activateWindow()

    def _on_settings(self) -> None:
        """فتح إعدادات النظام - للمالك فقط."""
        dlg = SettingsWindow(parent=self)
        dlg.exec()

    def _on_backup(self) -> None:
        """فتح نافذة النسخ الاحتياطية."""
        win = BackupWindow(user=self.user, parent=self)
        win.show()
        win.raise_()
        win.activateWindow()

    def _on_pos(self) -> None:
        """فتح نقطة البيع - واجهة منفصلة."""
        win = POSWindow(user=self.user, parent=None)
        win.setWindowFlags(win.windowFlags() | Qt.WindowType.Window)
        win.show()
        win.raise_()
        win.activateWindow()

    def _on_products(self) -> None:
        """فتح نافذة إدارة المنتجات."""
        win = ProductsWindow(user=self.user, parent=self)
        win.show()
        win.raise_()
        win.activateWindow()

    def _on_customers(self) -> None:
        """فتح نافذة إدارة العملاء والديون."""
        win = CustomersWindow(user=self.user, parent=self)
        win.show()
        win.raise_()
        win.activateWindow()

    def _on_suppliers(self) -> None:
        """فتح نافذة إدارة الموردين."""
        win = SuppliersWindow(user=self.user, parent=self)
        win.show()
        win.raise_()
        win.activateWindow()

    def _on_purchases(self) -> None:
        """فتح نافذة فواتير المشتريات."""
        win = PurchaseInvoicesWindow(user=self.user, parent=self)
        win.show()
        win.raise_()
        win.activateWindow()

    def _on_returns(self) -> None:
        """فتح نافذة المرتجعات."""
        win = ReturnsWindow(user=self.user, parent=self)
        win.show()
        win.raise_()
        win.activateWindow()

    def _on_shifts(self) -> None:
        """فتح نافذة ورديات الكاشير."""
        win = ShiftsWindow(user=self.user, parent=self)
        win.show()
        win.raise_()
        win.activateWindow()

    def _on_expenses(self) -> None:
        """فتح نافذة إدارة المصروفات."""
        win = ExpensesWindow(user=self.user, parent=self)
        win.show()
        win.raise_()
        win.activateWindow()
