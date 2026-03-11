"""
حالة الجلسة - المستخدم الحالي
Session state - current logged-in user
"""
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from src.models.user import User


class SessionState:
    """حالة الجلسة - تخزين المستخدم الحالي بعد تسجيل الدخول."""

    _current_user: "User | None" = None

    @classmethod
    def set_user(cls, user: "User | None") -> None:
        """تعيين المستخدم الحالي."""
        cls._current_user = user

    @classmethod
    def get_user(cls) -> "User | None":
        """جلب المستخدم الحالي."""
        return cls._current_user

    @classmethod
    def clear(cls) -> None:
        """مسح الجلسة (تسجيل الخروج)."""
        cls._current_user = None

    @classmethod
    def is_authenticated(cls) -> bool:
        """هل المستخدم مسجل الدخول؟"""
        return cls._current_user is not None
