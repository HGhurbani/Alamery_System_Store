"""
مستودع الورديات
Shift repository - cashier shifts
"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from src.models.expense import Expense
from src.models.sale import SalesInvoice
from src.models.shift import CashierShift

from src.models.return_ import SalesReturn


class ShiftRepository:
    """الوصول لبيانات الورديات."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_open_shift(self, cashier_id: int) -> CashierShift | None:
        """جلب الوردية المفتوحة للكاشير."""
        stmt = (
            select(CashierShift)
            .where(CashierShift.cashier_id == cashier_id)
            .where(CashierShift.status == "open")
            .where(CashierShift.closed_at.is_(None))
        )
        return self.session.scalars(stmt).first()

    def create_shift(self, cashier_id: int, opening_balance: Decimal | float = 0) -> CashierShift:
        """فتح وردية جديدة."""
        shift = CashierShift(
            cashier_id=cashier_id,
            opening_balance=Decimal(str(opening_balance)),
            status="open",
        )
        self.session.add(shift)
        self.session.flush()
        self.session.refresh(shift)
        return shift

    def get_shift_by_id(self, shift_id: int) -> CashierShift | None:
        """جلب وردية بالمعرف."""
        stmt = (
            select(CashierShift)
            .where(CashierShift.id == shift_id)
            .options(joinedload(CashierShift.cashier))
        )
        return self.session.scalars(stmt).first()

    def get_all_shifts(self, limit: int = 100) -> list[CashierShift]:
        """جلب جميع الورديات (للمالك)."""
        stmt = (
            select(CashierShift)
            .options(joinedload(CashierShift.cashier))
            .order_by(CashierShift.opened_at.desc())
            .limit(limit)
        )
        return list(self.session.scalars(stmt).all())

    def get_shifts_by_cashier(self, cashier_id: int, limit: int = 100) -> list[CashierShift]:
        """جلب ورديات كاشير معين."""
        stmt = (
            select(CashierShift)
            .where(CashierShift.cashier_id == cashier_id)
            .options(joinedload(CashierShift.cashier))
            .order_by(CashierShift.opened_at.desc())
            .limit(limit)
        )
        return list(self.session.scalars(stmt).all())

    def get_cash_sales_total(self, shift_id: int) -> Decimal:
        """مجموع المبيعات النقدية في الوردية."""
        stmt = (
            select(func.coalesce(func.sum(SalesInvoice.net_total), 0))
            .where(SalesInvoice.shift_id == shift_id)
            .where(SalesInvoice.payment_method.in_(["cash", "mixed"]))
        )
        return Decimal(str(self.session.scalars(stmt).scalar() or 0))

    def get_cash_returns_total(self, shift_id: int) -> Decimal:
        """مجموع المرتجعات النقدية في الوردية."""
        stmt = (
            select(func.coalesce(func.sum(SalesReturn.net_total), 0))
            .where(SalesReturn.shift_id == shift_id)
            .where(SalesReturn.return_type == "cash_refund")
        )
        return Decimal(str(self.session.scalars(stmt).scalar() or 0))

    def get_expenses_total(self, shift_id: int) -> Decimal:
        """مجموع المصروفات المرتبطة بالوردية."""
        stmt = (
            select(func.coalesce(func.sum(Expense.amount), 0))
            .where(Expense.shift_id == shift_id)
        )
        return Decimal(str(self.session.scalars(stmt).scalar() or 0))

    def close_shift(
        self,
        shift_id: int,
        actual_cash: Decimal | float,
        closed_at: datetime | None = None,
    ) -> CashierShift:
        """إغلاق الوردية."""
        shift = self.get_shift_by_id(shift_id)
        if not shift:
            raise ValueError("الوردية غير موجودة.")
        if shift.status == "closed":
            raise ValueError("الوردية مغلقة مسبقاً.")

        cash_sales = self.get_cash_sales_total(shift_id)
        cash_returns = self.get_cash_returns_total(shift_id)
        expenses = self.get_expenses_total(shift_id)

        expected = shift.opening_balance + cash_sales - cash_returns - expenses
        diff = Decimal(str(actual_cash)) - expected

        shift.closed_at = closed_at or datetime.now()
        shift.closing_balance = Decimal(str(actual_cash))
        shift.expected_balance = expected
        shift.difference = diff
        shift.status = "closed"

        self.session.flush()
        self.session.refresh(shift)
        return shift
