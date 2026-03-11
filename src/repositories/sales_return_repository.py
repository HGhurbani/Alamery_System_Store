"""
مستودع مرتجعات المبيعات
Sales return repository - data access
"""
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from src.models.return_ import SalesReturn, SalesReturnItem
from src.models.sale import SalesInvoice, SalesInvoiceItem


class SalesReturnRepository:
    """الوصول لبيانات مرتجعات المبيعات."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_next_return_number(self) -> str:
        """الحصول على رقم المرتجع التالي."""
        stmt = select(func.max(SalesReturn.id))
        max_id = self.session.scalars(stmt).scalar() or 0
        return f"SR-{max_id + 1:05d}"

    def get_sales_invoices_for_return(self, limit: int = 100) -> list[SalesInvoice]:
        """جلب فواتير المبيعات لاختيار مرتجع منها."""
        stmt = (
            select(SalesInvoice)
            .options(
                joinedload(SalesInvoice.customer),
                joinedload(SalesInvoice.items).joinedload(SalesInvoiceItem.product),
                joinedload(SalesInvoice.items).joinedload(SalesInvoiceItem.unit),
                joinedload(SalesInvoice.items).joinedload(SalesInvoiceItem.batch),
            )
            .order_by(SalesInvoice.created_at.desc())
            .limit(limit)
        )
        return list(self.session.scalars(stmt).all())

    def get_invoice_by_id(self, invoice_id: int) -> SalesInvoice | None:
        """جلب فاتورة مبيعات بالمعرف."""
        stmt = (
            select(SalesInvoice)
            .where(SalesInvoice.id == invoice_id)
            .options(
                joinedload(SalesInvoice.customer),
                joinedload(SalesInvoice.items).joinedload(SalesInvoiceItem.product),
                joinedload(SalesInvoice.items).joinedload(SalesInvoiceItem.unit),
                joinedload(SalesInvoice.items).joinedload(SalesInvoiceItem.batch),
            )
        )
        return self.session.scalars(stmt).first()
