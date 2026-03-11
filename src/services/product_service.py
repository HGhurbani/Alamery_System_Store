"""
خدمة المنتجات
Product service - business logic for product management
"""
from decimal import Decimal

from src.core.database import get_session
from src.models.product import Product, ProductBarcode, ProductUnit, Unit
from src.repositories.product_repository import ProductRepository


class ProductServiceError(Exception):
    """خطأ في خدمة المنتجات."""
    pass


class ProductService:
    """خدمة إدارة المنتجات."""

    @staticmethod
    def get_categories() -> list[tuple[int, str]]:
        """جلب التصنيفات - [(id, name_ar), ...]."""
        with get_session() as session:
            categories = ProductRepository(session).get_all_categories()
            return [(c.id, c.name_ar) for c in categories]

    @staticmethod
    def get_units() -> list[tuple[int, str]]:
        """جلب الوحدات - [(id, name_ar), ...]."""
        with get_session() as session:
            units = ProductRepository(session).get_all_units()
            return [(u.id, u.name_ar) for u in units]

    @staticmethod
    def search_products(
        query: str = "",
        category_id: int | None = None,
        include_inactive: bool = False,
    ) -> list[Product]:
        """البحث عن المنتجات."""
        with get_session() as session:
            return ProductRepository(session).search_products(
                query=query,
                category_id=category_id,
                include_inactive=include_inactive,
            )

    @staticmethod
    def get_product(product_id: int) -> Product | None:
        """جلب منتج بالمعرف."""
        with get_session() as session:
            return ProductRepository(session).get_product_by_id(product_id)

    @staticmethod
    def create_product(
        name_ar: str,
        base_unit_id: int,
        purchase_price: Decimal | float,
        sale_price: Decimal | float,
        category_id: int | None = None,
        name_en: str | None = None,
        min_stock: Decimal | float = 0,
        is_expiry_tracked: bool = False,
        notes: str | None = None,
        barcodes: list[str] | None = None,
        units: list[dict] | None = None,
    ) -> Product:
        """إنشاء منتج جديد."""
        name_ar = name_ar.strip()
        if not name_ar:
            raise ProductServiceError("يرجى إدخال اسم المنتج بالعربية.")

        if base_unit_id <= 0:
            raise ProductServiceError("يرجى اختيار الوحدة الأساسية.")

        purchase_price = Decimal(str(purchase_price))
        sale_price = Decimal(str(sale_price))
        if purchase_price < 0 or sale_price < 0:
            raise ProductServiceError("لا يمكن أن تكون الأسعار سالبة.")

        barcodes = barcodes or []
        units = units or []

        with get_session() as session:
            repo = ProductRepository(session)
            product = Product(
                name_ar=name_ar,
                name_en=name_en.strip() if name_en else None,
                category_id=category_id or None,
                base_unit_id=base_unit_id,
                purchase_price=purchase_price,
                sale_price=sale_price,
                min_stock=Decimal(str(min_stock)),
                is_expiry_tracked=is_expiry_tracked,
                notes=notes.strip() if notes else None,
            )
            for b in barcodes:
                b_clean = str(b).strip()
                if b_clean and repo.barcode_exists(b_clean):
                    raise ProductServiceError(f"الباركود '{b_clean}' مستخدم لمنتج آخر.")

            session.add(product)
            session.flush()

            for b in barcodes:
                b_clean = str(b).strip()
                if b_clean:
                    session.add(ProductBarcode(product_id=product.id, barcode=b_clean))

            if units:
                for u in units:
                    session.add(
                        ProductUnit(
                            product_id=product.id,
                            unit_id=u["unit_id"],
                            ratio_to_base=Decimal(str(u["ratio_to_base"])),
                            sale_price=Decimal(str(u["sale_price"])),
                            purchase_price=Decimal(str(u.get("purchase_price", 0))),
                        )
                    )

            session.refresh(product)
            return product

    @staticmethod
    def update_product(
        product_id: int,
        name_ar: str,
        base_unit_id: int,
        purchase_price: Decimal | float,
        sale_price: Decimal | float,
        category_id: int | None = None,
        name_en: str | None = None,
        min_stock: Decimal | float = 0,
        is_active: bool = True,
        is_expiry_tracked: bool = False,
        notes: str | None = None,
        barcodes: list[str] | None = None,
        units: list[dict] | None = None,
    ) -> Product:
        """تحديث منتج."""
        name_ar = name_ar.strip()
        if not name_ar:
            raise ProductServiceError("يرجى إدخال اسم المنتج بالعربية.")

        if base_unit_id <= 0:
            raise ProductServiceError("يرجى اختيار الوحدة الأساسية.")

        purchase_price = Decimal(str(purchase_price))
        sale_price = Decimal(str(sale_price))
        if purchase_price < 0 or sale_price < 0:
            raise ProductServiceError("لا يمكن أن تكون الأسعار سالبة.")

        barcodes = barcodes or []
        units = units or []

        with get_session() as session:
            repo = ProductRepository(session)
            product = repo.get_product_by_id(product_id)
            if not product:
                raise ProductServiceError("المنتج غير موجود.")

            for b in barcodes:
                b_clean = str(b).strip()
                if b_clean and repo.barcode_exists(b_clean, exclude_product_id=product_id):
                    raise ProductServiceError(f"الباركود '{b_clean}' مستخدم لمنتج آخر.")

            product.name_ar = name_ar
            product.name_en = name_en.strip() if name_en else None
            product.category_id = category_id or None
            product.base_unit_id = base_unit_id
            product.purchase_price = purchase_price
            product.sale_price = sale_price
            product.min_stock = Decimal(str(min_stock))
            product.is_active = is_active
            product.is_expiry_tracked = is_expiry_tracked
            product.notes = notes.strip() if notes else None

            # تحديث الباركودات
            for pb in list(product.barcodes):
                session.delete(pb)
            for b in barcodes:
                b_clean = str(b).strip()
                if b_clean:
                    session.add(ProductBarcode(product_id=product_id, barcode=b_clean))

            # تحديث الوحدات الإضافية
            for pu in list(product.units):
                session.delete(pu)
            for u in units:
                session.add(
                    ProductUnit(
                        product_id=product_id,
                        unit_id=u["unit_id"],
                        ratio_to_base=Decimal(str(u["ratio_to_base"])),
                        sale_price=Decimal(str(u["sale_price"])),
                        purchase_price=Decimal(str(u.get("purchase_price", 0))),
                    )
                )

            session.flush()
            session.refresh(product)
            return product

    @staticmethod
    def delete_product(product_id: int) -> None:
        """حذف منتج (تعطيل أو حذف فعلي)."""
        with get_session() as session:
            product = ProductRepository(session).get_product_by_id(product_id)
            if not product:
                raise ProductServiceError("المنتج غير موجود.")
            # تعطيل بدلاً من الحذف للحفاظ على السجلات
            product.is_active = False
            session.flush()
