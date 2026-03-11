"""
مستودع إعدادات التطبيق
Settings repository - application settings key-value store
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.settings import ApplicationSetting


class SettingsRepository:
    """الوصول لإعدادات التطبيق."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_all(self) -> list[ApplicationSetting]:
        """جلب جميع الإعدادات."""
        stmt = select(ApplicationSetting).order_by(ApplicationSetting.key)
        return list(self.session.scalars(stmt).all())

    def get_by_key(self, key: str) -> ApplicationSetting | None:
        """جلب إعداد بالمفتاح."""
        stmt = select(ApplicationSetting).where(ApplicationSetting.key == key)
        return self.session.scalars(stmt).first()

    def set_value(self, key: str, value: str, description: str | None = None) -> None:
        """تعيين قيمة إعداد - إنشاء أو تحديث."""
        row = self.get_by_key(key)
        if row:
            row.value = value
            if description is not None:
                row.description = description
        else:
            self.session.add(
                ApplicationSetting(key=key, value=value, description=description)
            )
        self.session.flush()
