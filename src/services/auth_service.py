"""
خدمة المصادقة
Authentication service - login, verify, session
"""
from typing import TYPE_CHECKING

from src.core.database import SessionLocal
from src.core.password import verify_password
from src.core.session_state import SessionState
from src.repositories.user_repository import UserRepository

if TYPE_CHECKING:
    from src.models.user import User


class AuthError(Exception):
    """خطأ في المصادقة."""
    pass


class AuthService:
    """خدمة تسجيل الدخول والتحقق."""

    @staticmethod
    def login(username: str, password: str) -> "User":
        """
        تسجيل الدخول.
        يُرجع المستخدم عند النجاح.
        يُرجع None أو يرفع AuthError عند الفشل.
        """
        username = username.strip()
        if not username:
            raise AuthError("يرجى إدخال اسم المستخدم.")
        if not password:
            raise AuthError("يرجى إدخال كلمة المرور.")

        session = SessionLocal()
        try:
            repo = UserRepository(session)
            user = repo.find_by_username(username)
            if not user:
                raise AuthError("اسم المستخدم أو كلمة المرور غير صحيحة.")

            if not verify_password(password, user.password_hash):
                raise AuthError("اسم المستخدم أو كلمة المرور غير صحيحة.")

            # تخزين المستخدم في حالة الجلسة
            SessionState.set_user(user)
            return user
        finally:
            session.close()

    @staticmethod
    def logout() -> None:
        """تسجيل الخروج."""
        SessionState.clear()

    @staticmethod
    def get_current_user() -> "User | None":
        """جلب المستخدم الحالي."""
        return SessionState.get_user()

    @staticmethod
    def is_authenticated() -> bool:
        """هل المستخدم مسجل الدخول؟"""
        return SessionState.is_authenticated()
