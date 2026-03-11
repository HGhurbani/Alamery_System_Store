"""
نافذة تقرير الورديات
Shifts report window - Arabic RTL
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

from src.core.permissions import has_permission, PermissionCode
from src.services.shift_service import ShiftService, ShiftServiceError

if TYPE_CHECKING:
    from src.models.user import User

from src.ui.close_shift_dialog import CloseShiftDialog
from src.ui.open_shift_dialog import OpenShiftDialog
from src.ui.theme import SPACE_MD, SPACE_XL


class ShiftsWindow(QMainWindow):
    """نافذة تقرير ورديات الكاشير."""

    def __init__(self, user: "User", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("ورديات الكاشير - بقالة العامري")
        self.setMinimumSize(900, 550)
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
        if has_permission(self.user, PermissionCode.SHIFTS_MANAGE):
            open_btn = QPushButton("فتح وردية")
            open_btn.clicked.connect(self._on_open)
            open_btn.setStyleSheet("background-color: #2d7d7d; color: white; font-weight: bold; border: none;")
            actions.addWidget(open_btn)
        refresh_btn = QPushButton("تحديث")
        refresh_btn.clicked.connect(self._load_shifts)
        actions.addWidget(refresh_btn)
        layout.addLayout(actions)

        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "الكاشير",
            "تاريخ الفتح",
            "تاريخ الإغلاق",
            "الرصيد الافتتاحي",
            "المتوقع",
            "الفعلي",
            "الفرق",
            "الحالة",
            "",
        ])
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.verticalHeader().setDefaultSectionSize(36)
        layout.addWidget(self.table)

        self._load_shifts()

    def _load_shifts(self) -> None:
        shifts = ShiftService.get_shifts_for_current_user()
        self._populate_table(shifts)

    def _populate_table(self, shifts: list[dict]) -> None:
        self.table.setRowCount(len(shifts))
        for row, s in enumerate(shifts):
            self.table.setItem(row, 0, QTableWidgetItem(s.get("cashier_name", "—")))
            opened = s["opened_at"].strftime("%Y-%m-%d %H:%M") if s.get("opened_at") else "—"
            self.table.setItem(row, 1, QTableWidgetItem(opened))
            closed = s["closed_at"].strftime("%Y-%m-%d %H:%M") if s.get("closed_at") else "—"
            self.table.setItem(row, 2, QTableWidgetItem(closed))
            self.table.setItem(row, 3, QTableWidgetItem(f"{s.get('opening_balance', 0):.2f}"))
            exp = s.get("expected_balance")
            expected = f"{exp:.2f}" if exp is not None else "—"
            self.table.setItem(row, 4, QTableWidgetItem(expected))
            act = s.get("closing_balance")
            actual = f"{act:.2f}" if act is not None else "—"
            self.table.setItem(row, 5, QTableWidgetItem(actual))
            diff = s.get("difference")
            diff_str = "—"
            if diff is not None:
                diff_str = f"{diff:+.2f}" if diff != 0 else "0.00"
            self.table.setItem(row, 6, QTableWidgetItem(diff_str))
            status = "مفتوحة" if s.get("status") == "open" else "مغلقة"
            self.table.setItem(row, 7, QTableWidgetItem(status))

            close_btn = QPushButton("إغلاق")
            close_btn.setEnabled(
                s.get("status") == "open" and s.get("cashier_id") == self.user.id
            )
            close_btn.clicked.connect(lambda checked, sid=s["id"]: self._on_close_by_id(sid))
            self.table.setCellWidget(row, 8, close_btn)

    def _on_open(self) -> None:
        dlg = OpenShiftDialog(parent=self)
        if dlg.exec():
            QMessageBox.information(self, "تم", "تم فتح الوردية بنجاح.")
            self._load_shifts()

    def _on_close_by_id(self, shift_id: int) -> None:
        dlg = CloseShiftDialog(shift_id=shift_id, parent=self)
        if dlg.exec():
            QMessageBox.information(self, "تم", "تم إغلاق الوردية بنجاح.")
            self._load_shifts()
