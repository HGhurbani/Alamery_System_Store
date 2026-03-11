"""
نماذج المخزون والحركات
Stock batches and inventory movements for expiry tracking
"""
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Date, DateTime, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.base import Base


class StockBatch(Base):
    """
    دفعة مخزون - لتتبع الكميات حسب تاريخ الصلاحية.
    يدعم FIFO ومراقبة الصلاحية.
    """

    __tablename__ = "stock_batches"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
    )
    unit_id: Mapped[int] = mapped_column(
        ForeignKey("units.id", ondelete="RESTRICT"),
        nullable=False,
    )
    quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 4),
        default=0,
        nullable=False,
    )
    expiry_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    batch_number: Mapped[str | None] = mapped_column(String(50), nullable=True)
    # مصدر الدفعة (من فاتورة مشتريات)
    purchase_invoice_item_id: Mapped[int | None] = mapped_column(
        ForeignKey("purchase_invoice_items.id", ondelete="SET NULL"),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=func.now(),
        nullable=False,
    )

    product: Mapped["Product"] = relationship("Product")
    unit: Mapped["Unit"] = relationship("Unit")


class InventoryMovement(Base):
    """
    حركة مخزون - سجل تدقيق لكل تغيير في الكمية.
    reference_type: 'sale' | 'purchase' | 'return_sale' | 'return_purchase' | 'adjustment' | 'expiry'
    """

    __tablename__ = "inventory_movements"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
    )
    unit_id: Mapped[int] = mapped_column(
        ForeignKey("units.id", ondelete="RESTRICT"),
        nullable=False,
    )
    # موجب = إضافة، سالب = خصم
    quantity: Mapped[Decimal] = mapped_column(
        Numeric(14, 4),
        nullable=False,
    )
    movement_type: Mapped[str] = mapped_column(String(30), nullable=False)
    reference_type: Mapped[str] = mapped_column(String(30), nullable=False)
    reference_id: Mapped[int | None] = mapped_column(nullable=True)
    batch_id: Mapped[int | None] = mapped_column(
        ForeignKey("stock_batches.id", ondelete="SET NULL"),
        nullable=True,
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=func.now(),
        nullable=False,
    )

    product: Mapped["Product"] = relationship("Product")
    unit: Mapped["Unit"] = relationship("Unit")
    batch: Mapped["StockBatch | None"] = relationship("StockBatch")
