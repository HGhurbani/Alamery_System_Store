"""
مستودع المبيعات
Sales repository - invoice numbers, stock batches
"""
from datetime import date
from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from src.models.inventory import StockBatch
from src.models.product import Product, ProductBarcode, ProductUnit
from src.models.sale import SalesInvoice, SalesInvoiceItem
from src.models.shift import CashierShift


class SalesRepository:
    """الوصول لبيانات المبيعات والمخزون."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_invoice_by_id(self, invoice_id: int) -> SalesInvoice | None:
        """جلب فاتورة مبيعات بالمعرف."""
        stmt = (
            select(SalesInvoice)
            .where(SalesInvoice.id == invoice_id)
            .options(
                joinedload(SalesInvoice.customer),
                joinedload(SalesInvoice.cashier),
                joinedload(SalesInvoice.items).joinedload(SalesInvoiceItem.product),
                joinedload(SalesInvoice.items).joinedload(SalesInvoiceItem.unit),
            )
        )
        return self.session.scalars(stmt).first()

    def get_next_invoice_number(self) -> str:
        """الحصول على رقم الفاتورة التالي."""
        from sqlalchemy import func
        stmt = select(func.max(SalesInvoice.id))
        max_id = self.session.scalars(stmt).scalar() or 0
        return f"SAL-{max_id + 1:05d}"

    def get_available_batches(
        self,
        product_id: int,
        unit_id: int,
    ) -> list[tuple[StockBatch, Decimal]]:
        """
        جلب الدفعات المتاحة للمنتج والوحدة (FIFO - الأقدم أولاً).
        يُرجع قائمة (batch, available_quantity).
        """
        stmt = (
            select(StockBatch)
            .where(StockBatch.product_id == product_id)
            .where(StockBatch.unit_id == unit_id)
            .where(StockBatch.quantity > 0)
            .order_by(
                func.coalesce(StockBatch.expiry_date, date(9999, 12, 31)).asc(),
                StockBatch.created_at.asc(),
            )
        )
        batches = list(self.session.scalars(stmt).all())
        return [(b, b.quantity) for b in batches]

    def find_product_by_barcode(
        self,
        barcode: str,
    ) -> tuple[Product | None, int | None]:
        """
        البحث عن منتج بالباركود.
        يُرجع (product, unit_id) - unit_id من الباركود أو الوحدة الأساسية.
        """
        stmt = select(ProductBarcode).where(ProductBarcode.barcode == barcode.strip())
        pb = self.session.scalars(stmt).first()
        if not pb:
            return None, None
        stmt = (
            select(Product)
            .where(Product.id == pb.product_id)
            .where(Product.is_active == True)
            .options(joinedload(Product.units).joinedload(ProductUnit.unit))
        )
        product = self.session.scalars(stmt).first()
        if not product:
            return None, None
        unit_id = pb.unit_id or product.base_unit_id
        return product, unit_id
