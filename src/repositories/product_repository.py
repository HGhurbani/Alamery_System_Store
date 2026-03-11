"""
مستودع المنتجات
Product repository - data access for products, categories, units
"""
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from src.models.product import Category, Product, ProductBarcode, ProductUnit, Unit


class ProductRepository:
    """الوصول لبيانات المنتجات."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_all_categories(self) -> list[Category]:
        """جلب جميع التصنيفات."""
        stmt = select(Category).order_by(Category.name_ar)
        return list(self.session.scalars(stmt).all())

    def get_all_units(self) -> list[Unit]:
        """جلب جميع الوحدات."""
        stmt = select(Unit).order_by(Unit.name_ar)
        return list(self.session.scalars(stmt).all())

    def search_products(
        self,
        query: str = "",
        category_id: int | None = None,
        include_inactive: bool = False,
    ) -> list[Product]:
        """البحث عن المنتجات بالاسم أو الباركود أو التصنيف."""
        stmt = (
            select(Product)
            .options(
                joinedload(Product.category),
                joinedload(Product.base_unit),
                joinedload(Product.units).joinedload(ProductUnit.unit),
                joinedload(Product.barcodes),
            )
            .order_by(Product.name_ar)
        )

        if not include_inactive:
            stmt = stmt.where(Product.is_active == True)

        if category_id is not None:
            stmt = stmt.where(Product.category_id == category_id)

        if query and query.strip():
            q = query.strip()
            barcode_subq = select(ProductBarcode.product_id).where(
                ProductBarcode.barcode.ilike(f"%{q}%")
            )
            stmt = stmt.where(
                or_(
                    Product.name_ar.ilike(f"%{q}%"),
                    Product.id.in_(barcode_subq),
                )
            )

        return list(self.session.scalars(stmt).all())

    def get_product_by_id(self, product_id: int) -> Product | None:
        """جلب منتج بالمعرف."""
        stmt = (
            select(Product)
            .where(Product.id == product_id)
            .options(
                joinedload(Product.category),
                joinedload(Product.base_unit),
                joinedload(Product.units).joinedload(ProductUnit.unit),
                joinedload(Product.barcodes).joinedload(ProductBarcode.unit),
            )
        )
        return self.session.scalars(stmt).first()

    def find_by_barcode(self, barcode: str) -> Product | None:
        """البحث عن منتج بالباركود."""
        stmt = (
            select(Product)
            .join(ProductBarcode, ProductBarcode.product_id == Product.id)
            .where(ProductBarcode.barcode == barcode.strip())
            .where(Product.is_active == True)
            .options(
                joinedload(Product.category),
                joinedload(Product.base_unit),
                joinedload(Product.units).joinedload(ProductUnit.unit),
                joinedload(Product.barcodes),
            )
        )
        return self.session.scalars(stmt).first()

    def barcode_exists(self, barcode: str, exclude_product_id: int | None = None) -> bool:
        """التحقق من وجود باركود (للتكرار)."""
        stmt = select(ProductBarcode).where(ProductBarcode.barcode == barcode.strip())
        if exclude_product_id is not None:
            stmt = stmt.where(ProductBarcode.product_id != exclude_product_id)
        return self.session.scalars(stmt).first() is not None
