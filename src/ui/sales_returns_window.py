"""
نافذة مرتجعات المبيعات
Sales returns window - Arabic RTL
"""
from typing import TYPE_CHECKING

from PySide6.QtWidgets import (
    QHBoxLayout,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from src.services.sales_return_service import SalesReturnService

if TYPE_CHECKING:
    from src.models.user import User

from src.ui.sales_return_dialog import SalesReturnDialog


class SalesReturnsWindow(QMainWindow):
    """نافذة مرتجعات المبيعات."""

    def __init__(self, user: "User", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("مرتجعات المبيعات - بقالة العامري")
        self.setMinimumSize(700, 500)
        self.setup_ui()

    def setup_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        actions = QHBoxLayout()
        add_btn = QPushButton("مرتجع مبيعات جديد")
        add_btn.clicked.connect(self._on_add)
        actions.addWidget(add_btn)
        layout.addLayout(actions)

        info = QPushButton("مرتجعات المبيعات: استرداد نقدي، إرجاع لحساب العميل، استبدال منتج")
        info.setFlat(True)
        info.setEnabled(False)
        layout.addWidget(info)

        layout.addStretch()

    def _on_add(self) -> None:
        dlg = SalesReturnDialog(parent=self)
        if dlg.exec():
            QMessageBox.information(self, "تم", "تم إنشاء المرتجع بنجاح.")
