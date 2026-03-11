"""
مستودع مرتجعات المشتريات
Purchase return repository - data access
"""
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from src.models.inventory import StockBatch
from src.models.purchase import PurchaseInvoice, PurchaseInvoiceItem
from src.models.return_ import PurchaseReturn, PurchaseReturnItem


class PurchaseReturnRepository:
    """الوصول لبيانات مرتجعات المشتريات."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_next_return_number(self) -> str:
        """الحصول على رقم المرتجع التالي."""
        stmt = select(func.max(PurchaseReturn.id))
        max_id = self.session.scalars(stmt).scalar() or 0
        return f"PR-{max_id + 1:05d}"

    def get_purchase_invoices_for_return(self, limit: int = 100) -> list[PurchaseInvoice]:
        """جلب فواتير المشتريات لاختيار مرتجع منها."""
        stmt = (
            select(PurchaseInvoice)
            .options(
                joinedload(PurchaseInvoice.supplier),
                joinedload(PurchaseInvoice.items).joinedload(PurchaseInvoiceItem.product),
                joinedload(PurchaseInvoice.items).joinedload(PurchaseInvoiceItem.unit),
            )
            .order_by(PurchaseInvoice.created_at.desc())
            .limit(limit)
        )
        return list(self.session.scalars(stmt).all())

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

    def get_batch_for_purchase_item(self, purchase_item_id: int) -> StockBatch | None:
        """جلب دفعة المخزون المرتبطة ببند فاتورة المشتريات."""
        stmt = (
            select(StockBatch)
            .where(StockBatch.purchase_invoice_item_id == purchase_item_id)
            .where(StockBatch.quantity > 0)
        )
        return self.session.scalars(stmt).first()
