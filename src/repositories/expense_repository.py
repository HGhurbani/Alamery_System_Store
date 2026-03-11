"""
مستودع المصروفات
Expense repository - data access for expenses and categories
"""
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from src.models.expense import Expense, ExpenseCategory


class ExpenseRepository:
    """الوصول لبيانات المصروفات."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_all_categories(self) -> list[ExpenseCategory]:
        """جلب تصنيفات المصروفات."""
        stmt = select(ExpenseCategory).order_by(ExpenseCategory.name_ar)
        return list(self.session.scalars(stmt).all())

    def search_expenses(
        self,
        category_id: int | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> list[Expense]:
        """البحث عن المصروفات بالفلاتر."""
        stmt = (
            select(Expense)
            .options(joinedload(Expense.category))
            .order_by(Expense.expense_date.desc(), Expense.id.desc())
        )
        if category_id is not None:
            stmt = stmt.where(Expense.category_id == category_id)
        if date_from is not None:
            stmt = stmt.where(Expense.expense_date >= date_from)
        if date_to is not None:
            stmt = stmt.where(Expense.expense_date <= date_to)
        return list(self.session.scalars(stmt).all())

    def get_expense_by_id(self, expense_id: int) -> Expense | None:
        """جلب مصروف بالمعرف."""
        stmt = (
            select(Expense)
            .where(Expense.id == expense_id)
            .options(joinedload(Expense.category))
        )
        return self.session.scalars(stmt).first()
