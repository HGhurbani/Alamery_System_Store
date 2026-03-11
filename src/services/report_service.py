"""
خدمة التقارير
Report service - business logic and permission checks
"""
from datetime import date

from src.core.database import get_session
from src.core.permissions import can_view_profit_reports
from src.core.session_state import SessionState
from src.repositories.report_repository import ReportRepository


class ReportServiceError(Exception):
    """خطأ في خدمة التقارير."""
    pass


class ReportService:
    """خدمة التقارير."""

    @staticmethod
    def daily_sales(date_from: date | None, date_to: date | None) -> list[dict]:
        """تقرير المبيعات اليومية."""
        with get_session() as session:
            return ReportRepository(session).daily_sales(date_from, date_to)

    @staticmethod
    def profit_report(date_from: date | None, date_to: date | None) -> list[dict]:
        """تقرير الأرباح - للمالك فقط."""
        user = SessionState.get_user()
        if not can_view_profit_reports(user):
            raise ReportServiceError("ليس لديك صلاحية عرض تقرير الأرباح.")
        with get_session() as session:
            return ReportRepository(session).profit_report(date_from, date_to)

    @staticmethod
    def best_selling_products(
        date_from: date | None, date_to: date | None, limit: int = 50
    ) -> list[dict]:
        """أكثر المنتجات مبيعاً."""
        with get_session() as session:
            return ReportRepository(session).best_selling_products(
                date_from, date_to, limit
            )

    @staticmethod
    def stock_movement(
        date_from: date | None, date_to: date | None, limit: int = 500
    ) -> list[dict]:
        """حركات المخزون."""
        with get_session() as session:
            return ReportRepository(session).stock_movement(
                date_from, date_to, limit
            )

    @staticmethod
    def debts_report() -> list[dict]:
        """تقرير الديون."""
        with get_session() as session:
            return ReportRepository(session).debts_report()

    @staticmethod
    def purchases_report(
        date_from: date | None, date_to: date | None
    ) -> list[dict]:
        """تقرير المشتريات."""
        with get_session() as session:
            return ReportRepository(session).purchases_report(date_from, date_to)

    @staticmethod
    def cashier_report(
        date_from: date | None, date_to: date | None
    ) -> list[dict]:
        """تقرير الكاشير."""
        with get_session() as session:
            return ReportRepository(session).cashier_report(date_from, date_to)

    @staticmethod
    def near_expiry_products(days: int = 30) -> list[dict]:
        """منتجات قريبة من انتهاء الصلاحية."""
        with get_session() as session:
            return ReportRepository(session).near_expiry_products(days)

    @staticmethod
    def low_quantity_products() -> list[dict]:
        """منتجات قليلة الكمية."""
        with get_session() as session:
            return ReportRepository(session).low_quantity_products()

    @staticmethod
    def expenses_report(
        date_from: date | None, date_to: date | None
    ) -> list[dict]:
        """تقرير المصروفات."""
        with get_session() as session:
            return ReportRepository(session).expenses_report(date_from, date_to)

    @staticmethod
    def shifts_report(
        date_from: date | None, date_to: date | None
    ) -> list[dict]:
        """تقرير الورديات."""
        with get_session() as session:
            return ReportRepository(session).shifts_report(date_from, date_to)
