"""
خدمة إعدادات التطبيق
Settings service - get/set application settings
"""
from src.core.database import get_session
from src.repositories.settings_repository import SettingsRepository


# مفاتيح الإعدادات المعروفة
class SettingKey:
    """مفاتيح الإعدادات."""
    STORE_NAME = "store_name"
    STORE_ADDRESS = "store_address"
    RECEIPT_FOOTER = "receipt_footer"
    CURRENCY = "currency"


# القيم الافتراضية
DEFAULTS = {
    SettingKey.STORE_NAME: "بقالة العامري",
    SettingKey.STORE_ADDRESS: "",
    SettingKey.RECEIPT_FOOTER: "شكراً لزيارتكم",
    SettingKey.CURRENCY: "ريال",
}


class SettingsService:
    """خدمة إعدادات التطبيق."""

    @staticmethod
    def get_all() -> dict[str, str]:
        """جلب جميع الإعدادات كقاموس key -> value."""
        with get_session() as session:
            rows = SettingsRepository(session).get_all()
            result = dict(DEFAULTS)
            for r in rows:
                result[r.key] = r.value or ""
            return result

    @staticmethod
    def get(key: str) -> str:
        """جلب قيمة إعداد."""
        with get_session() as session:
            row = SettingsRepository(session).get_by_key(key)
            if row and row.value is not None:
                return row.value
            return DEFAULTS.get(key, "")

    @staticmethod
    def set_many(settings: dict[str, str]) -> None:
        """تعيين عدة إعدادات."""
        descriptions = {
            SettingKey.STORE_NAME: "اسم المتجر",
            SettingKey.STORE_ADDRESS: "عنوان المتجر",
            SettingKey.RECEIPT_FOOTER: "نص تذييل الإيصال",
            SettingKey.CURRENCY: "العملة",
        }
        with get_session() as session:
            repo = SettingsRepository(session)
            for key, value in settings.items():
                desc = descriptions.get(key)
                repo.set_value(key, value or "", desc)
