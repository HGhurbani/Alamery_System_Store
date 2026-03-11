"""
نماذج المنتجات والوحدات
Product, Unit, Category, and Barcode models
"""
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.base import Base, TimestampMixin


class Category(Base, TimestampMixin):
    """تصنيف المنتجات - ألبان، مشروبات، إلخ."""

    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name_ar: Mapped[str] = mapped_column(String(100), nullable=False)
    name_en: Mapped[str | None] = mapped_column(String(100), nullable=True)
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
    )
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    parent: Mapped["Category | None"] = relationship(
        "Category",
        remote_side="Category.id",
        back_populates="children",
    )
    children: Mapped[list["Category"]] = relationship("Category", back_populates="parent")
    products: Mapped[list["Product"]] = relationship("Product", back_populates="category")


class Unit(Base, TimestampMixin):
    """وحدة القياس - قطعة، كيلو، علبة، إلخ."""

    __tablename__ = "units"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name_ar: Mapped[str] = mapped_column(String(50), nullable=False)
    name_en: Mapped[str | None] = mapped_column(String(50), nullable=True)
    # نسبة التحويل للوحدة الأساسية (مثلاً: العلبة = 24 قطعة)
    base_ratio: Mapped[Decimal] = mapped_column(
        Numeric(12, 4),
        default=1,
        nullable=False,
    )
    is_base: Mapped[bool] = mapped_column(default=False, nullable=False)

    product_units: Mapped[list["ProductUnit"]] = relationship(
        "ProductUnit",
        back_populates="unit",
    )
    product_barcodes: Mapped[list["ProductBarcode"]] = relationship(
        "ProductBarcode",
        back_populates="unit",
    )


class Product(Base, TimestampMixin):
    """المنتج - صنف للبيع."""

    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name_ar: Mapped[str] = mapped_column(String(200), nullable=False)
    name_en: Mapped[str | None] = mapped_column(String(200), nullable=True)
    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id", ondelete="SET NULL"),
        nullable=True,
    )
    base_unit_id: Mapped[int] = mapped_column(
        ForeignKey("units.id", ondelete="RESTRICT"),
        nullable=False,
    )
    # سعر الشراء الافتراضي (بالوحدة الأساسية)
    purchase_price: Mapped[Decimal] = mapped_column(
        Numeric(12, 4),
        default=0,
        nullable=False,
    )
    # سعر البيع الافتراضي (بالوحدة الأساسية)
    sale_price: Mapped[Decimal] = mapped_column(
        Numeric(12, 4),
        default=0,
        nullable=False,
    )
    min_stock: Mapped[Decimal] = mapped_column(
        Numeric(12, 4),
        default=0,
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    is_expiry_tracked: Mapped[bool] = mapped_column(default=False, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    category: Mapped["Category | None"] = relationship("Category", back_populates="products")
    base_unit: Mapped["Unit"] = relationship("Unit")
    units: Mapped[list["ProductUnit"]] = relationship(
        "ProductUnit",
        back_populates="product",
        cascade="all, delete-orphan",
    )
    barcodes: Mapped[list["ProductBarcode"]] = relationship(
        "ProductBarcode",
        back_populates="product",
        cascade="all, delete-orphan",
    )


class ProductUnit(Base, TimestampMixin):
    """ربط المنتج بوحدات متعددة مع أسعار ونسب تحويل."""

    __tablename__ = "product_units"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
    )
    unit_id: Mapped[int] = mapped_column(
        ForeignKey("units.id", ondelete="CASCADE"),
        nullable=False,
    )
    # كم من الوحدة الأساسية = وحدة واحدة من هذه الوحدة
    ratio_to_base: Mapped[Decimal] = mapped_column(
        Numeric(12, 4),
        nullable=False,
    )
    sale_price: Mapped[Decimal] = mapped_column(
        Numeric(12, 4),
        nullable=False,
    )
    purchase_price: Mapped[Decimal] = mapped_column(
        Numeric(12, 4),
        default=0,
        nullable=False,
    )

    product: Mapped["Product"] = relationship("Product", back_populates="units")
    unit: Mapped["Unit"] = relationship("Unit", back_populates="product_units")


class ProductBarcode(Base, TimestampMixin):
    """باركود للمنتج - قد يكون لكل وحدة باركود مختلف."""

    __tablename__ = "product_barcodes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"),
        nullable=False,
    )
    unit_id: Mapped[int | None] = mapped_column(
        ForeignKey("units.id", ondelete="CASCADE"),
        nullable=True,
    )
    barcode: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)

    product: Mapped["Product"] = relationship("Product", back_populates="barcodes")
    unit: Mapped["Unit | None"] = relationship("Unit", back_populates="product_barcodes")
