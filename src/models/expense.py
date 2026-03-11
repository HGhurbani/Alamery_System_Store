"""
نماذج المصروفات
Expense categories and expenses
"""
from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.base import Base, TimestampMixin


class ExpenseCategory(Base, TimestampMixin):
    """تصنيف المصروفات - إيجار، كهرباء، رواتب، إلخ."""

    __tablename__ = "expense_categories"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name_ar: Mapped[str] = mapped_column(String(100), nullable=False)
    name_en: Mapped[str | None] = mapped_column(String(100), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    expenses: Mapped[list["Expense"]] = relationship(
        "Expense",
        back_populates="category",
    )


class Expense(Base, TimestampMixin):
    """مصروف مسجل."""

    __tablename__ = "expenses"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    category_id: Mapped[int] = mapped_column(
        ForeignKey("expense_categories.id", ondelete="RESTRICT"),
        nullable=False,
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    expense_date: Mapped[date] = mapped_column(Date, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    receipt_number: Mapped[str | None] = mapped_column(String(50), nullable=True)
    shift_id: Mapped[int | None] = mapped_column(
        ForeignKey("cashier_shifts.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_by_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )

    category: Mapped["ExpenseCategory"] = relationship(
        "ExpenseCategory",
        back_populates="expenses",
    )
    shift: Mapped["CashierShift | None"] = relationship("CashierShift")
    created_by: Mapped["User | None"] = relationship("User")
