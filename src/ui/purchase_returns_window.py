"""
نافذة مرتجعات المشتريات
Purchase returns window - Arabic RTL
"""
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

if TYPE_CHECKING:
    from src.models.user import User

from src.ui.purchase_return_dialog import PurchaseReturnDialog


class PurchaseReturnsWindow(QMainWindow):
    """نافذة مرتجعات المشتريات."""

    def __init__(self, user: "User", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("مرتجعات المشتريات - بقالة العامري")
        self.setMinimumSize(700, 500)
        self.setup_ui()

    def setup_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        actions = QHBoxLayout()
        add_btn = QPushButton("مرتجع مشتريات جديد")
        add_btn.clicked.connect(self._on_add)
        actions.addWidget(add_btn)
        layout.addLayout(actions)

        info = QPushButton("مرتجعات المشتريات: إرجاع بضاعة للمورد وتعديل رصيد حسابه")
        info.setFlat(True)
        info.setEnabled(False)
        layout.addWidget(info)

        layout.addStretch()

    def _on_add(self) -> None:
        dlg = PurchaseReturnDialog(parent=self)
        if dlg.exec():
            QMessageBox.information(self, "تم", "تم إنشاء المرتجع بنجاح.")
