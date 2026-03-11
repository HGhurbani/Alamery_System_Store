"""
نافذة تسجيل الدخول
Login window - Arabic RTL, professional branded layout
"""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QFormLayout,
    QFrame,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from src.models.user import User
from src.services.auth_service import AuthError, AuthService
from src.ui.theme import (
    COLOR_BG_CARD,
    FONT_SIZE_TITLE,
    RADIUS_LG,
    SPACE_LG,
    SPACE_MD,
    SPACE_XL,
    get_error_label_style,
)


class LoginWindow(QDialog):
    """نافذة تسجيل الدخول - واجهة احترافية مركزة."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._user: User | None = None
        self.setWindowTitle("تسجيل الدخول - بقالة العامري")
        self.setFixedSize(420, 380)
        self.setup_ui()

    def setup_ui(self) -> None:
        """إعداد واجهة المستخدم."""
        layout = QVBoxLayout(self)
        layout.setSpacing(SPACE_XL)
        layout.setContentsMargins(SPACE_XL * 2, SPACE_XL * 2, SPACE_XL * 2, SPACE_XL * 2)

        # بطاقة المحتوى
        card = QFrame()
        card.setObjectName("loginCard")
        card.setStyleSheet(f"""
            QFrame#loginCard {{
                background-color: {COLOR_BG_CARD};
                border-radius: {RADIUS_LG}px;
                padding: {SPACE_XL}px;
            }}
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(SPACE_LG)

        # عنوان
        title = QLabel("بقالة العامري")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet(f"""
            font-size: {FONT_SIZE_TITLE}px;
            font-weight: bold;
            color: #2c3e50;
        """)
        card_layout.addWidget(title)

        subtitle = QLabel("نظام نقاط البيع")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #7f8c8d; font-size: 13px;")
        card_layout.addWidget(subtitle)

        card_layout.addSpacing(SPACE_LG)

        # نموذج الدخول
        form = QFormLayout()
        form.setSpacing(SPACE_MD)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("اسم المستخدم")
        self.username_input.setMaxLength(50)
        self.username_input.setMinimumHeight(40)
        form.addRow("اسم المستخدم:", self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("كلمة المرور")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setMaxLength(100)
        self.password_input.setMinimumHeight(40)
        form.addRow("كلمة المرور:", self.password_input)

        card_layout.addLayout(form)

        # رسالة الخطأ (مخفية افتراضياً)
        self.error_label = QLabel()
        self.error_label.setStyleSheet(get_error_label_style())
        self.error_label.setWordWrap(True)
        self.error_label.setVisible(False)
        card_layout.addWidget(self.error_label)

        # زر الدخول
        self.login_btn = QPushButton("دخول")
        self.login_btn.setDefault(True)
        self.login_btn.setMinimumHeight(44)
        self.login_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #2d7d7d;
                color: white;
                font-weight: bold;
                font-size: 14px;
                border: none;
                border-radius: 6px;
            }}
            QPushButton:hover {{
                background-color: #246b6b;
            }}
            QPushButton:pressed {{
                background-color: #1d5a5a;
            }}
        """)
        self.login_btn.clicked.connect(self.on_login)
        card_layout.addWidget(self.login_btn)

        layout.addWidget(card)

    def _show_error(self, message: str) -> None:
        """عرض رسالة خطأ بالعربية."""
        self.error_label.setText(message)
        self.error_label.setVisible(True)

    def _clear_error(self) -> None:
        """إخفاء رسالة الخطأ."""
        self.error_label.setText("")
        self.error_label.setVisible(False)

    def on_login(self) -> None:
        """معالج زر الدخول - التحقق من المصادقة."""
        self._clear_error()

        username = self.username_input.text().strip()
        password = self.password_input.text()

        try:
            user = AuthService.login(username, password)
            self._user = user
            self.accept()
        except AuthError as e:
            self._show_error(str(e))
        except Exception as e:
            self._show_error("حدث خطأ غير متوقع. يرجى المحاولة مرة أخرى.")

    def get_user(self) -> User | None:
        """إرجاع المستخدم المسجل بعد نجاح الدخول."""
        return self._user
