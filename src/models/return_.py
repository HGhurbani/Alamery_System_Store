"""
نماذج المرتجعات
Sales returns and purchase returns
"""
from decimal import Decimal

from sqlalchemy import ForeignKey, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.base import Base, TimestampMixin


class SalesReturn(Base, TimestampMixin):
    """مرتجع مبيعات."""

    __tablename__ = "sales_returns"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    return_number: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    sales_invoice_id: Mapped[int | None] = mapped_column(
        ForeignKey("sales_invoices.id", ondelete="SET NULL"),
        nullable=True,
    )  # اختياري لمرتجعات يدوية
    # cash_refund | return_to_account | replacement
    return_type: Mapped[str] = mapped_column(String(30), default="cash_refund", nullable=False)
    customer_id: Mapped[int | None] = mapped_column(
        ForeignKey("customers.id", ondelete="SET NULL"),
        nullable=True,
    )
    cashier_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    shift_id: Mapped[int | None] = mapped_column(
        ForeignKey("cashier_shifts.id", ondelete="SET NULL"),
        nullable=True,
    )
    total: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    discount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    tax: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    net_total: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="completed", nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    sales_invoice: Mapped["SalesInvoice | None"] = relationship("SalesInvoice")
    customer: Mapped["Customer | None"] = relationship("Customer")
    cashier: Mapped["User"] = relationship("User")
    items: Mapped[list["SalesReturnItem"]] = relationship(
        "SalesReturnItem",
        back_populates="return_",
        cascade="all, delete-orphan",
    )


class SalesReturnItem(Base, TimestampMixin):
    """بند مرتجع مبيعات."""

    __tablename__ = "sales_return_items"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    return_id: Mapped[int] = mapped_column(
        ForeignKey("sales_returns.id", ondelete="CASCADE"),
        nullable=False,
    )
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False,
    )
    unit_id: Mapped[int] = mapped_column(
        ForeignKey("units.id", ondelete="RESTRICT"),
        nullable=False,
    )
    quantity: Mapped[Decimal] = mapped_column(Numeric(14, 4), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    discount: Mapped[Decimal] = mapped_column(Numeric(12, 4), default=0, nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    batch_id: Mapped[int | None] = mapped_column(
        ForeignKey("stock_batches.id", ondelete="SET NULL"),
        nullable=True,
    )

    return_: Mapped["SalesReturn"] = relationship(
        "SalesReturn",
        back_populates="items",
    )
    product: Mapped["Product"] = relationship("Product")
    unit: Mapped["Unit"] = relationship("Unit")
    batch: Mapped["StockBatch | None"] = relationship("StockBatch")


class PurchaseReturn(Base, TimestampMixin):
    """مرتجع مشتريات."""

    __tablename__ = "purchase_returns"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    return_number: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    purchase_invoice_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_invoices.id", ondelete="RESTRICT"),
        nullable=False,
    )
    total: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    discount: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    tax: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    net_total: Mapped[Decimal] = mapped_column(Numeric(14, 2), default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="completed", nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    purchase_invoice: Mapped["PurchaseInvoice"] = relationship("PurchaseInvoice")
    items: Mapped[list["PurchaseReturnItem"]] = relationship(
        "PurchaseReturnItem",
        back_populates="return_",
        cascade="all, delete-orphan",
    )


class PurchaseReturnItem(Base, TimestampMixin):
    """بند مرتجع مشتريات."""

    __tablename__ = "purchase_return_items"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    return_id: Mapped[int] = mapped_column(
        ForeignKey("purchase_returns.id", ondelete="CASCADE"),
        nullable=False,
    )
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"),
        nullable=False,
    )
    unit_id: Mapped[int] = mapped_column(
        ForeignKey("units.id", ondelete="RESTRICT"),
        nullable=False,
    )
    quantity: Mapped[Decimal] = mapped_column(Numeric(14, 4), nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(12, 4), nullable=False)
    discount: Mapped[Decimal] = mapped_column(Numeric(12, 4), default=0, nullable=False)
    total: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    batch_id: Mapped[int | None] = mapped_column(
        ForeignKey("stock_batches.id", ondelete="SET NULL"),
        nullable=True,
    )

    return_: Mapped["PurchaseReturn"] = relationship(
        "PurchaseReturn",
        back_populates="items",
    )
    product: Mapped["Product"] = relationship("Product")
    unit: Mapped["Unit"] = relationship("Unit")
    batch: Mapped["StockBatch | None"] = relationship("StockBatch")
