"""
مستودع المستخدمين
User repository - data access for users
"""
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from src.models.user import Role, User


class UserRepository:
    """الوصول لبيانات المستخدمين."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def find_by_username(self, username: str) -> User | None:
        """البحث عن مستخدم باسم المستخدم."""
        stmt = (
            select(User)
            .where(User.username == username.strip())
            .where(User.is_active == True)
            .options(joinedload(User.role).joinedload(Role.permissions))
        )
        return self.session.scalars(stmt).first()

    def get_by_id(self, user_id: int) -> User | None:
        """جلب مستخدم بالمعرف."""
        stmt = (
            select(User)
            .where(User.id == user_id)
            .where(User.is_active == True)
            .options(joinedload(User.role).joinedload(Role.permissions))
        )
        return self.session.scalars(stmt).first()
