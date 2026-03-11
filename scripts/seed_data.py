"""
إدخال البيانات الأولية
Seed initial data: owner user, cashier user, roles, permissions, base units
"""
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from src.core.password import hash_password


def seed_database(session, force_update_passwords: bool = False) -> None:
    """Insert seed data if tables are empty."""
    from src.models import (
        ApplicationSetting,
        Category,
        ExpenseCategory,
        Permission,
        Role,
        Unit,
        User,
    )

    # تحديث كلمات المرور للمستخدمين الموجودين (بعد الترقية من hashlib إلى bcrypt)
    if force_update_passwords:
        for u in session.query(User).filter(User.username.in_(["owner", "cashier"])):
            u.password_hash = hash_password("owner123" if u.username == "owner" else "cashier123")
        session.flush()
        return

    # Skip if already seeded
    if session.query(User).count() > 0:
        return

    # Permissions
    permissions = [
        Permission(code="pos_sale", name_ar="إجراء مبيع", description="فتح مبيع"),
        Permission(code="pos_return", name_ar="إرجاع مبيع", description="إرجاع مبيعات"),
        Permission(code="inventory_view", name_ar="عرض المخزون", description="عرض المخزون"),
        Permission(code="inventory_edit", name_ar="تعديل المخزون", description="تعديل الكميات"),
        Permission(code="customers_manage", name_ar="إدارة العملاء", description="إضافة وتعديل العملاء"),
        Permission(code="suppliers_manage", name_ar="إدارة الموردين", description="إدارة الموردين"),
        Permission(code="purchases_manage", name_ar="إدارة المشتريات", description="إدخال المشتريات"),
        Permission(code="expenses_manage", name_ar="إدارة المصروفات", description="إدخال المصروفات"),
        Permission(code="shifts_manage", name_ar="إدارة الورديات", description="فتح وإغلاق الورديات"),
        Permission(code="reports_view", name_ar="عرض التقارير", description="عرض التقارير الأساسية"),
        Permission(code="reports_profit", name_ar="تقارير الأرباح", description="عرض تقارير الأرباح - للمالك فقط"),
        Permission(code="settings_manage", name_ar="إدارة الإعدادات", description="تعديل إعدادات النظام"),
        Permission(code="users_manage", name_ar="إدارة المستخدمين", description="إضافة وتعديل المستخدمين"),
        Permission(code="backup_manage", name_ar="النسخ الاحتياطي", description="إنشاء نسخ احتياطية"),
    ]
    session.add_all(permissions)
    session.flush()

    # Roles
    owner_role = Role(
        name_ar="مالك",
        name_en="Owner",
        description="صلاحيات كاملة",
    )
    session.add(owner_role)
    session.flush()
    owner_role.permissions = permissions

    cashier_role = Role(
        name_ar="كاشير",
        name_en="Cashier",
        description="مبيعات وإرجاع فقط",
    )
    session.add(cashier_role)
    session.flush()
    # الكاشير: مبيعات، إرجاع، عرض المخزون، تقارير أساسية
    cashier_permissions = [
        p for p in permissions
        if p.code in ("pos_sale", "pos_return", "inventory_view", "reports_view")
    ]
    cashier_role.permissions = cashier_permissions

    # Users
    owner = User(
        username="owner",
        password_hash=hash_password("owner123"),
        full_name="مالك المتجر",
        role_id=owner_role.id,
        is_active=True,
    )
    session.add(owner)

    cashier = User(
        username="cashier",
        password_hash=hash_password("cashier123"),
        full_name="كاشير",
        role_id=cashier_role.id,
        is_active=True,
    )
    session.add(cashier)

    # Product categories
    categories = [
        Category(name_ar="ألبان وأجبان"),
        Category(name_ar="مشروبات"),
        Category(name_ar="معلبات"),
        Category(name_ar="سناكس"),
        Category(name_ar="تنظيف"),
        Category(name_ar="أخرى"),
    ]
    session.add_all(categories)

    # Base units
    units = [
        Unit(name_ar="قطعة", name_en="Piece", base_ratio=1, is_base=True),
        Unit(name_ar="كيلوغرام", name_en="Kg", base_ratio=1, is_base=True),
        Unit(name_ar="لتر", name_en="Liter", base_ratio=1, is_base=True),
        Unit(name_ar="علبة", name_en="Box", base_ratio=24, is_base=False),
        Unit(name_ar="كرتونة", name_en="Carton", base_ratio=12, is_base=False),
    ]
    session.add_all(units)

    # Expense categories
    expense_categories = [
        ExpenseCategory(name_ar="إيجار", name_en="Rent"),
        ExpenseCategory(name_ar="كهرباء", name_en="Electricity"),
        ExpenseCategory(name_ar="رواتب", name_en="Salaries"),
        ExpenseCategory(name_ar="مصروفات أخرى", name_en="Other"),
    ]
    session.add_all(expense_categories)

    # Default settings
    settings = [
        ApplicationSetting(key="store_name", value="بقالة العامري", description="اسم المتجر"),
        ApplicationSetting(key="store_address", value="", description="عنوان المتجر"),
        ApplicationSetting(key="receipt_footer", value="شكراً لزيارتكم", description="نص تذييل الإيصال"),
        ApplicationSetting(key="currency", value="ريال", description="العملة"),
    ]
    session.add_all(settings)


def main(force_update_passwords: bool = False) -> None:
    """Run seed."""
    from src.core.database import SessionLocal, init_db

    init_db()
    session = SessionLocal()
    try:
        seed_database(session, force_update_passwords=force_update_passwords)
        session.commit()
        if force_update_passwords:
            print("Passwords updated successfully.")
        else:
            print("Seed data inserted successfully.")
    except Exception as e:
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    main()
