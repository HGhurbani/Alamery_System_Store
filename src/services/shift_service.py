"""
خدمة الورديات
Shift service - open/close cashier shifts, expected cash calculation
"""
from datetime import datetime
from decimal import Decimal

from src.core.database import get_session
from src.core.session_state import SessionState
from src.models.shift import CashierShift
from src.repositories.shift_repository import ShiftRepository


class ShiftServiceError(Exception):
    """خطأ في خدمة الورديات."""
    pass


class ShiftService:
    """خدمة إدارة ورديات الكاشير."""

    @staticmethod
    def get_open_shift(cashier_id: int | None = None) -> CashierShift | None:
        """جلب الوردية المفتوحة للكاشير."""
        user = SessionState.get_user()
        cid = cashier_id or (user.id if user else None)
        if not cid:
            return None
        with get_session() as session:
            return ShiftRepository(session).get_open_shift(cid)

    @staticmethod
    def get_or_create_shift(cashier_id: int | None = None, opening_balance: float = 0) -> CashierShift:
        """جلب الوردية المفتوحة أو فتح وردية جديدة."""
        user = SessionState.get_user()
        cid = cashier_id or (user.id if user else None)
        if not cid:
            raise ShiftServiceError("يجب تسجيل الدخول أولاً.")
        with get_session() as session:
            repo = ShiftRepository(session)
            shift = repo.get_open_shift(cid)
            if shift:
                return shift
            return repo.create_shift(cid, opening_balance)

    @staticmethod
    def open_shift(opening_balance: Decimal | float = 0) -> CashierShift:
        """فتح وردية جديدة برصيد افتتاحي."""
        user = SessionState.get_user()
        if not user:
            raise ShiftServiceError("يجب تسجيل الدخول أولاً.")
        with get_session() as session:
            repo = ShiftRepository(session)
            existing = repo.get_open_shift(user.id)
            if existing:
                raise ShiftServiceError("لديك وردية مفتوحة بالفعل. أغلِقها أولاً.")
            return repo.create_shift(user.id, opening_balance)

    @staticmethod
    def get_shift_summary(shift_id: int) -> dict:
        """
        حساب ملخص الوردية: المبيعات النقدية، المرتجعات، المصروفات، الرصيد المتوقع.
        """
        with get_session() as session:
            repo = ShiftRepository(session)
            shift = repo.get_shift_by_id(shift_id)
            if not shift:
                raise ShiftServiceError("الوردية غير موجودة.")

            cash_sales = repo.get_cash_sales_total(shift_id)
            cash_returns = repo.get_cash_returns_total(shift_id)
            expenses = repo.get_expenses_total(shift_id)
            expected = shift.opening_balance + cash_sales - cash_returns - expenses

            return {
                "shift": shift,
                "opening_balance": shift.opening_balance,
                "cash_sales": cash_sales,
                "cash_returns": cash_returns,
                "expenses": expenses,
                "expected_balance": expected,
            }

    @staticmethod
    def close_shift(shift_id: int, actual_cash: Decimal | float) -> CashierShift:
        """إغلاق الوردية بإدخال الرصيد الفعلي."""
        user = SessionState.get_user()
        if not user:
            raise ShiftServiceError("يجب تسجيل الدخول أولاً.")
        with get_session() as session:
            repo = ShiftRepository(session)
            shift = repo.get_shift_by_id(shift_id)
            if not shift:
                raise ShiftServiceError("الوردية غير موجودة.")
            if shift.cashier_id != user.id:
                raise ShiftServiceError("لا يمكنك إغلاق وردية كاشير آخر.")
            if shift.status == "closed":
                raise ShiftServiceError("الوردية مغلقة مسبقاً.")
            return repo.close_shift(shift_id, actual_cash)

    @staticmethod
    def get_shifts_for_current_user(limit: int = 100) -> list[dict]:
        """
        جلب الورديات حسب الصلاحية - إرجاع قائمة من القواميس.
        المالك: جميع الورديات. الكاشير: وردياته فقط.
        """
        user = SessionState.get_user()
        if not user:
            return []
        is_owner = user.role and user.role.name_ar == "مالك"
        with get_session() as session:
            repo = ShiftRepository(session)
            shifts = repo.get_all_shifts(limit) if is_owner else repo.get_shifts_by_cashier(user.id, limit)
            return [
                {
                    "id": s.id,
                    "cashier_id": s.cashier_id,
                    "cashier_name": s.cashier.full_name if s.cashier else "—",
                    "opened_at": s.opened_at,
                    "closed_at": s.closed_at,
                    "opening_balance": float(s.opening_balance),
                    "expected_balance": float(s.expected_balance) if s.expected_balance is not None else None,
                    "closing_balance": float(s.closing_balance) if s.closing_balance is not None else None,
                    "difference": float(s.difference) if s.difference is not None else None,
                    "status": s.status,
                }
                for s in shifts
            ]
