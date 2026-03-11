"""
نموذج إعدادات التطبيق
Application settings - key-value store
"""
from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base import Base, TimestampMixin


class ApplicationSetting(Base, TimestampMixin):
    """إعداد التطبيق - مفتاح وقيمة."""

    __tablename__ = "application_settings"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    key: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    value: Mapped[str | None] = mapped_column(Text, nullable=True)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)
