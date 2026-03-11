"""
نافذة استعادة النسخة الاحتياطية
Restore backup dialog - owner only, Arabic RTL
"""
from pathlib import Path
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QHeaderView,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.services.backup_service import (
    BackupServiceError,
    get_available_backups,
    restore_backup,
)


if TYPE_CHECKING:
    from src.models.user import User


class RestoreBackupDialog(QDialog):
    """نافذة استعادة نسخة احتياطية - للمالك فقط."""

    def __init__(self, user: "User", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("استعادة نسخة احتياطية")
        self.setMinimumSize(550, 400)
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels([
            "اسم الملف",
            "الحجم",
            "التاريخ",
            "",
        ])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.table)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.RestoreDefaults
            | QDialogButtonBox.StandardButton.Cancel
        )
        restore_btn = buttons.button(QDialogButtonBox.StandardButton.RestoreDefaults)
        restore_btn.setText("استعادة المحدد")
        restore_btn.clicked.connect(self._on_restore)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self._load_backups()

    def _load_backups(self) -> None:
        backups = get_available_backups()
        self.table.setRowCount(len(backups))
        for row, b in enumerate(backups):
            self.table.setItem(row, 0, QTableWidgetItem(b["name"]))
            size_kb = b["size"] / 1024
            self.table.setItem(row, 1, QTableWidgetItem(f"{size_kb:.1f} KB"))
            dt = b["modified"]
            self.table.setItem(row, 2, QTableWidgetItem(dt.strftime("%Y-%m-%d %H:%M")))
            self.table.item(row, 0).setData(Qt.ItemDataRole.UserRole, b["path"])

    def _on_restore(self) -> None:
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(
                self,
                "تنبيه",
                "يرجى اختيار نسخة احتياطية للاستعادة.",
            )
            return

        path = self.table.item(row, 0).data(Qt.ItemDataRole.UserRole)
        if not path or not isinstance(path, Path):
            QMessageBox.warning(self, "تنبيه", "النسخة المحددة غير صالحة.")
            return

        reply = QMessageBox.warning(
            self,
            "تأكيد الاستعادة",
            "استعادة النسخة الاحتياطية ستحل محل قاعدة البيانات الحالية.\n"
            "يُفضّل إغلاق التطبيق وإعادة تشغيله بعد الاستعادة.\n\n"
            "هل تريد المتابعة؟",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            restore_backup(path)
            QMessageBox.information(
                self,
                "تم",
                "تم استعادة النسخة الاحتياطية بنجاح.\n"
                "يُفضّل إغلاق التطبيق وإعادة تشغيله الآن.",
            )
            self.accept()
        except BackupServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))
