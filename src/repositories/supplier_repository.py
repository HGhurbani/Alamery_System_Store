"""
مستودع الموردين
Supplier repository - data access for suppliers
"""
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from src.models.party import Supplier, SupplierPayment
from src.models.purchase import PurchaseInvoice


class SupplierRepository:
    """الوصول لبيانات الموردين."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def search_suppliers(
        self,
        query: str = "",
        include_inactive: bool = False,
    ) -> list[Supplier]:
        """البحث عن الموردين بالاسم أو الهاتف."""
        stmt = select(Supplier).order_by(Supplier.name)

        if not include_inactive:
            stmt = stmt.where(Supplier.is_active == True)

        if query and query.strip():
            q = query.strip()
            stmt = stmt.where(
                or_(
                    Supplier.name.ilike(f"%{q}%"),
                    Supplier.phone.ilike(f"%{q}%"),
                )
            )

        return list(self.session.scalars(stmt).all())

    def get_supplier_by_id(self, supplier_id: int) -> Supplier | None:
        """جلب مورد بالمعرف."""
        stmt = select(Supplier).where(Supplier.id == supplier_id)
        return self.session.scalars(stmt).first()

    def get_purchase_invoices(self, supplier_id: int) -> list[PurchaseInvoice]:
        """جلب فواتير المشتريات من المورد."""
        stmt = (
            select(PurchaseInvoice)
            .where(PurchaseInvoice.supplier_id == supplier_id)
            .order_by(PurchaseInvoice.created_at.desc())
        )
        return list(self.session.scalars(stmt).all())

    def get_supplier_payments(self, supplier_id: int) -> list[SupplierPayment]:
        """جلب دفعات المورد."""
        stmt = (
            select(SupplierPayment)
            .where(SupplierPayment.supplier_id == supplier_id)
            .order_by(SupplierPayment.payment_date, SupplierPayment.created_at)
        )
        return list(self.session.scalars(stmt).all())
