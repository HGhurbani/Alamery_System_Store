"""
نقطة الدخول الرئيسية - بقالة العامري
Main application entry point
"""
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QDialog

from config.settings import APP_NAME, RTL_LAYOUT
from src.core.database import init_db
from src.ui.theme import get_app_stylesheet
from src.ui.dashboard import Dashboard
from src.ui.login_window import LoginWindow


def _on_app_about_to_quit() -> None:
    """نسخ احتياطي تلقائي عند إغلاق التطبيق."""
    try:
        from src.services.backup_service import create_backup
        create_backup(backup_type="on_close", notes="نسخة تلقائية عند الإغلاق")
    except Exception:
        pass  # لا نعطل الإغلاق إذا فشل النسخ


def main() -> int:
    """تشغيل التطبيق."""
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)

    # RTL للواجهة العربية
    if RTL_LAYOUT:
        app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

    # تطبيق نظام التصميم الموحد
    app.setStyleSheet(get_app_stylesheet())

    # تهيئة قاعدة البيانات
    init_db()

    # نافذة تسجيل الدخول
    login = LoginWindow()
    if login.exec() != QDialog.DialogCode.Accepted:
        return 0

    user = login.get_user()
    if not user:
        return 0

    # نسخ احتياطي تلقائي عند إغلاق التطبيق
    app.aboutToQuit.connect(_on_app_about_to_quit)

    # لوحة التحكم - تمرير المستخدم للصلاحيات
    dashboard = Dashboard(user=user)
    dashboard.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
