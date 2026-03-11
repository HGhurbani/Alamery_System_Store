"""
نافذة المرتجعات
Returns window - sales and purchase returns - Arabic RTL
"""
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QGridLayout,
    QMainWindow,
    QPushButton,
    QWidget,
)

if TYPE_CHECKING:
    from src.models.user import User

from src.ui.purchase_returns_window import PurchaseReturnsWindow
from src.ui.sales_returns_window import SalesReturnsWindow
from src.ui.theme import COLOR_BG_CARD, COLOR_BORDER, SPACE_XL


class ReturnsWindow(QMainWindow):
    """نافذة المرتجعات - مبيعات ومشتريات."""

    def __init__(self, user: "User", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("المرتجعات - بقالة العامري")
        self.setMinimumSize(500, 400)
        self.setup_ui()

    def setup_ui(self) -> None:
        central = QWidget()
        central.setStyleSheet("background-color: #f5f5f5;")
        self.setCentralWidget(central)
        layout = QGridLayout(central)
        layout.setSpacing(SPACE_XL)
        layout.setContentsMargins(SPACE_XL, SPACE_XL, SPACE_XL, SPACE_XL)

        card_style = f"""
            QPushButton {{
                background-color: {COLOR_BG_CARD};
                color: #2c3e50;
                border: 1px solid {COLOR_BORDER};
                border-radius: 8px;
                padding: 20px;
                font-size: 14px;
                font-weight: bold;
                text-align: center;
            }}
            QPushButton:hover {{
                background-color: #f0f7f7;
                border-color: #4a90a4;
            }}
        """
        sales_btn = QPushButton("مرتجعات المبيعات\n(استرداد نقدي / إرجاع للحساب / استبدال)")
        sales_btn.setMinimumSize(220, 100)
        sales_btn.setStyleSheet(card_style)
        sales_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        sales_btn.clicked.connect(self._on_sales_returns)

        purchase_btn = QPushButton("مرتجعات المشتريات\n(إرجاع للمورد)")
        purchase_btn.setMinimumSize(220, 100)
        purchase_btn.setStyleSheet(card_style)
        purchase_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        purchase_btn.clicked.connect(self._on_purchase_returns)

        layout.addWidget(sales_btn, 0, 0)
        layout.addWidget(purchase_btn, 0, 1)

    def _on_sales_returns(self) -> None:
        win = SalesReturnsWindow(user=self.user, parent=self)
        win.show()
        win.raise_()
        win.activateWindow()

    def _on_purchase_returns(self) -> None:
        win = PurchaseReturnsWindow(user=self.user, parent=self)
        win.show()
        win.raise_()
        win.activateWindow()
