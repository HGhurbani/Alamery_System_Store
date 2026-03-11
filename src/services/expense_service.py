"""
خدمة المصروفات
Expense service - business logic for expense management
"""
from datetime import date
from decimal import Decimal

from src.core.database import get_session
from src.models.expense import Expense
from src.repositories.expense_repository import ExpenseRepository


class ExpenseServiceError(Exception):
    """خطأ في خدمة المصروفات."""
    pass


class ExpenseService:
    """خدمة إدارة المصروفات."""

    @staticmethod
    def get_categories() -> list[tuple[int, str]]:
        """جلب تصنيفات المصروفات - [(id, name_ar), ...]."""
        with get_session() as session:
            categories = ExpenseRepository(session).get_all_categories()
            return [(c.id, c.name_ar) for c in categories]

    @staticmethod
    def search_expenses(
        category_id: int | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> list[dict]:
        """البحث عن المصروفات - إرجاع قائمة من القواميس."""
        with get_session() as session:
            expenses = ExpenseRepository(session).search_expenses(
                category_id=category_id,
                date_from=date_from,
                date_to=date_to,
            )
            return [
                {
                    "id": e.id,
                    "category_id": e.category_id,
                    "category_name": e.category.name_ar,
                    "amount": float(e.amount),
                    "expense_date": e.expense_date,
                    "description": e.description or "",
                    "receipt_number": e.receipt_number or "",
                }
                for e in expenses
            ]

    @staticmethod
    def create_expense(
        category_id: int,
        amount: Decimal | float,
        expense_date: date,
        description: str | None = None,
        receipt_number: str | None = None,
        shift_id: int | None = None,
        created_by_id: int | None = None,
    ) -> Expense:
        """تسجيل مصروف جديد."""
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ExpenseServiceError("المبلغ يجب أن يكون أكبر من صفر.")

        with get_session() as session:
            expense = Expense(
                category_id=category_id,
                amount=amount,
                expense_date=expense_date,
                description=description.strip() if description else None,
                receipt_number=receipt_number.strip() if receipt_number else None,
                shift_id=shift_id,
                created_by_id=created_by_id,
            )
            session.add(expense)
            session.flush()
            return expense

    @staticmethod
    def update_expense(
        expense_id: int,
        category_id: int,
        amount: Decimal | float,
        expense_date: date,
        description: str | None = None,
        receipt_number: str | None = None,
    ) -> None:
        """تحديث مصروف."""
        amount = Decimal(str(amount))
        if amount <= 0:
            raise ExpenseServiceError("المبلغ يجب أن يكون أكبر من صفر.")

        with get_session() as session:
            expense = ExpenseRepository(session).get_expense_by_id(expense_id)
            if not expense:
                raise ExpenseServiceError("المصروف غير موجود.")
            expense.category_id = category_id
            expense.amount = amount
            expense.expense_date = expense_date
            expense.description = description.strip() if description else None
            expense.receipt_number = receipt_number.strip() if receipt_number else None
            session.flush()

    @staticmethod
    def delete_expense(expense_id: int) -> None:
        """حذف مصروف."""
        with get_session() as session:
            expense = ExpenseRepository(session).get_expense_by_id(expense_id)
            if not expense:
                raise ExpenseServiceError("المصروف غير موجود.")
            session.delete(expense)
            session.flush()
