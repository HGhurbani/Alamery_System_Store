"""
نافذة إدارة النسخ الاحتياطية
Backup management window - Arabic RTL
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
from src.services.backup_service import (
    BackupServiceError,
    create_backup,
    get_backup_logs,
    get_available_backups,
)

if TYPE_CHECKING:
    from src.models.user import User

from src.ui.restore_backup_dialog import RestoreBackupDialog
from src.ui.theme import SPACE_MD, SPACE_XL


class BackupWindow(QMainWindow):
    """نافذة إدارة النسخ الاحتياطية."""

    def __init__(self, user: "User", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("النسخ الاحتياطية - بقالة العامري")
        self.setMinimumSize(650, 450)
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
        backup_btn = QPushButton("إنشاء نسخة احتياطية الآن")
        backup_btn.clicked.connect(self._on_backup)
        backup_btn.setStyleSheet("background-color: #2d7d7d; color: white; font-weight: bold; border: none;")
        actions.addWidget(backup_btn)

        if has_permission(self.user, PermissionCode.BACKUP_MANAGE):
            restore_btn = QPushButton("استعادة نسخة احتياطية")
            restore_btn.clicked.connect(self._on_restore)
            actions.addWidget(restore_btn)

        refresh_btn = QPushButton("تحديث")
        refresh_btn.clicked.connect(self._load_logs)
        actions.addWidget(refresh_btn)
        layout.addLayout(actions)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels([
            "المسار",
            "النوع",
            "التاريخ",
            "ملاحظات",
        ])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setDefaultSectionSize(36)
        layout.addWidget(self.table)

        self._load_logs()

    def _load_logs(self) -> None:
        logs = get_backup_logs()
        self.table.setRowCount(len(logs))
        for row, log in enumerate(logs):
            self.table.setItem(row, 0, QTableWidgetItem(log.get("file_path", "")))
            type_label = {"auto": "تلقائي", "manual": "يدوي", "on_close": "عند الإغلاق"}.get(
                log.get("backup_type", ""), log.get("backup_type", "")
            )
            self.table.setItem(row, 1, QTableWidgetItem(type_label))
            created = log.get("created_at")
            dt = created.strftime("%Y-%m-%d %H:%M") if created else ""
            self.table.setItem(row, 2, QTableWidgetItem(dt))
            self.table.setItem(row, 3, QTableWidgetItem(log.get("notes", "") or ""))

    def _on_backup(self) -> None:
        try:
            path = create_backup(backup_type="manual", notes="نسخة يدوية")
            QMessageBox.information(
                self,
                "تم",
                f"تم إنشاء النسخة الاحتياطية بنجاح.\n{path.name}",
            )
            self._load_logs()
        except BackupServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))

    def _on_restore(self) -> None:
        dlg = RestoreBackupDialog(user=self.user, parent=self)
        if dlg.exec():
            self._load_logs()
