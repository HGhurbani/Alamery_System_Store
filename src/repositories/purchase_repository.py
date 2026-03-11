"""
مستودع المشتريات
Purchase repository - data access for purchase invoices
"""
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from src.models.purchase import PurchaseInvoice, PurchaseInvoiceItem


class PurchaseRepository:
    """الوصول لبيانات المشتريات."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_next_invoice_number(self) -> str:
        """الحصول على رقم الفاتورة التالي."""
        stmt = select(func.max(PurchaseInvoice.id))
        max_id = self.session.scalars(stmt).scalar() or 0
        return f"PUR-{max_id + 1:05d}"

    def get_invoice_by_id(self, invoice_id: int) -> PurchaseInvoice | None:
        """جلب فاتورة مشتريات بالمعرف."""
        stmt = (
            select(PurchaseInvoice)
            .where(PurchaseInvoice.id == invoice_id)
            .options(
                joinedload(PurchaseInvoice.supplier),
                joinedload(PurchaseInvoice.items).joinedload(PurchaseInvoiceItem.product),
                joinedload(PurchaseInvoice.items).joinedload(PurchaseInvoiceItem.unit),
            )
        )
        return self.session.scalars(stmt).first()

    def get_all_invoices(self, limit: int = 100) -> list[PurchaseInvoice]:
        """جلب فواتير المشتريات الأخيرة."""
        stmt = (
            select(PurchaseInvoice)
            .options(joinedload(PurchaseInvoice.supplier))
            .order_by(PurchaseInvoice.created_at.desc())
            .limit(limit)
        )
        return list(self.session.scalars(stmt).all())
