"""
نموذج سجلات النسخ الاحتياطي
Backup log for tracking backup operations
"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.base import Base


class BackupLog(Base):
    """سجل عملية نسخ احتياطي."""

    __tablename__ = "backup_logs"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    backup_type: Mapped[str] = mapped_column(String(30), nullable=False)  # manual, auto, on_close
    created_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=func.now(),
        nullable=False,
    )

    created_by: Mapped["User | None"] = relationship("User")
