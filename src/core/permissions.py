"""
أدوات التحقق من الصلاحيات
Permission guard utilities
"""
from functools import wraps
from typing import TYPE_CHECKING, Callable, TypeVar

if TYPE_CHECKING:
    from src.models.user import User

F = TypeVar("F", bound=Callable)

# رموز الصلاحيات - يجب أن تتطابق مع قاعدة البيانات
class PermissionCode:
    """رموز الصلاحيات."""
    POS_SALE = "pos_sale"
    POS_RETURN = "pos_return"
    INVENTORY_VIEW = "inventory_view"
    INVENTORY_EDIT = "inventory_edit"
    CUSTOMERS_MANAGE = "customers_manage"
    SUPPLIERS_MANAGE = "suppliers_manage"
    PURCHASES_MANAGE = "purchases_manage"
    EXPENSES_MANAGE = "expenses_manage"
    SHIFTS_MANAGE = "shifts_manage"
    REPORTS_VIEW = "reports_view"
    REPORTS_PROFIT = "reports_profit"  # تقارير الأرباح - للمالك فقط
    SETTINGS_MANAGE = "settings_manage"
    USERS_MANAGE = "users_manage"
    BACKUP_MANAGE = "backup_manage"


def get_permission_codes(user: "User | None") -> set[str]:
    """جلب رموز صلاحيات المستخدم."""
    if not user or not user.role:
        return set()
    return {p.code for p in user.role.permissions}


def has_permission(user: "User | None", code: str) -> bool:
    """التحقق من وجود صلاحية للمستخدم."""
    if not user:
        return False
    # المالك له صلاحيات كاملة
    if user.role and user.role.name_ar == "مالك":
        return True
    return code in get_permission_codes(user)


def require_permission(user: "User | None", code: str) -> None:
    """
    رفع استثناء إذا لم يكن للمستخدم الصلاحية.
    يُستخدم لحماية الإجراءات الحساسة.
    """
    if not has_permission(user, code):
        raise PermissionError(f"ليس لديك صلاحية: {code}")


def can_view_profit_reports(user: "User | None") -> bool:
    """هل يمكن للمستخدم عرض تقارير الأرباح؟"""
    return has_permission(user, PermissionCode.REPORTS_PROFIT)


def can_manage_settings(user: "User | None") -> bool:
    """هل يمكن للمستخدم إدارة الإعدادات؟"""
    return has_permission(user, PermissionCode.SETTINGS_MANAGE)


def can_manage_users(user: "User | None") -> bool:
    """هل يمكن للمستخدم إدارة المستخدمين؟"""
    return has_permission(user, PermissionCode.USERS_MANAGE)


def guard_permission(user: "User | None", code: str) -> bool:
    """
    حارس صلاحية للواجهة - يُرجع True إذا كان مسموحاً، False إذا ممنوعاً.
    استخدمه لإخفاء/إظهار عناصر الواجهة.
    """
    return has_permission(user, code)


def with_permission_guard(code: str, get_user: Callable[[], "User | None"]):
    """
    مصفوفة لحماية إجراء - يرفع PermissionError إذا لم تكن الصلاحية متوفرة.
    مثال:
        @with_permission_guard(PermissionCode.SETTINGS_MANAGE, lambda: SessionState.get_user())
        def on_open_settings(self):
            ...
    """

    def decorator(func: F) -> F:
        @wraps(func)
        def wrapper(*args, **kwargs):
            user = get_user()
            if not has_permission(user, code):
                raise PermissionError("ليس لديك صلاحية تنفيذ هذا الإجراء.")
            return func(*args, **kwargs)

        return wrapper  # type: ignore[return-value]

    return decorator
