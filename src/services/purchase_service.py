"""
خدمة المشتريات
Purchase service - business logic for purchase invoices and stock update
"""
from datetime import date
from decimal import Decimal

from src.core.database import get_session
from src.models.inventory import InventoryMovement, StockBatch
from src.models.party import Supplier
from src.models.purchase import PurchaseInvoice, PurchaseInvoiceItem
from src.repositories.purchase_repository import PurchaseRepository
from src.repositories.supplier_repository import SupplierRepository


class PurchaseServiceError(Exception):
    """خطأ في خدمة المشتريات."""
    pass


class PurchaseService:
    """خدمة إدارة المشتريات."""

    @staticmethod
    def get_next_invoice_number() -> str:
        """الحصول على رقم الفاتورة التالي."""
        with get_session() as session:
            return PurchaseRepository(session).get_next_invoice_number()

    @staticmethod
    def get_invoice(invoice_id: int) -> PurchaseInvoice | None:
        """جلب فاتورة مشتريات."""
        with get_session() as session:
            return PurchaseRepository(session).get_invoice_by_id(invoice_id)

    @staticmethod
    def get_all_invoices(limit: int = 100) -> list[PurchaseInvoice]:
        """جلب فواتير المشتريات."""
        with get_session() as session:
            return PurchaseRepository(session).get_all_invoices(limit=limit)

    @staticmethod
    def create_purchase_invoice(
        supplier_id: int,
        payment_method: str,
        items: list[dict],
        discount: Decimal | float = 0,
        tax: Decimal | float = 0,
        notes: str | None = None,
    ) -> PurchaseInvoice:
        """
        إنشاء فاتورة مشتريات وتحديث المخزون.
        items: [{product_id, unit_id, quantity, unit_price, expiry_date?, batch_number?}]
        """
        if not items:
            raise PurchaseServiceError("يرجى إدخال بند واحد على الأقل.")

        payment_method = payment_method or "debt"
        payment_method = payment_method.lower()
        if payment_method not in ("cash", "debt", "mixed"):
            payment_method = "debt"

        with get_session() as session:
            repo = PurchaseRepository(session)
            supplier_repo = SupplierRepository(session)

            supplier = supplier_repo.get_supplier_by_id(supplier_id)
            if not supplier:
                raise PurchaseServiceError("المورد غير موجود.")

            invoice_number = repo.get_next_invoice_number()

            total = Decimal("0")
            invoice_items = []

            for item in items:
                qty = Decimal(str(item.get("quantity", 0)))
                price = Decimal(str(item.get("unit_price", 0)))
                item_discount = Decimal(str(item.get("discount", 0)))
                item_total = qty * price - item_discount
                if qty <= 0 or price < 0:
                    continue
                total += item_total
                invoice_items.append({
                    "product_id": item["product_id"],
                    "unit_id": item["unit_id"],
                    "quantity": qty,
                    "unit_price": price,
                    "discount": item_discount,
                    "total": item_total,
                    "expiry_date": item.get("expiry_date"),
                    "batch_number": item.get("batch_number"),
                })

            if not invoice_items:
                raise PurchaseServiceError("يرجى إدخال بند واحد على الأقل.")

            discount = Decimal(str(discount))
            tax = Decimal(str(tax))
            net_total = total - discount + tax

            invoice = PurchaseInvoice(
                invoice_number=invoice_number,
                supplier_id=supplier_id,
                total=total,
                discount=discount,
                tax=tax,
                net_total=net_total,
                payment_method=payment_method,
                notes=notes.strip() if notes else None,
            )
            session.add(invoice)
            session.flush()

            for it in invoice_items:
                pi_item = PurchaseInvoiceItem(
                    invoice_id=invoice.id,
                    product_id=it["product_id"],
                    unit_id=it["unit_id"],
                    quantity=it["quantity"],
                    unit_price=it["unit_price"],
                    discount=it["discount"],
                    total=it["total"],
                    expiry_date=it["expiry_date"],
                    batch_number=it["batch_number"],
                )
                session.add(pi_item)
                session.flush()

                # إنشاء دفعة مخزون وتحديث الحركات
                batch = StockBatch(
                    product_id=it["product_id"],
                    unit_id=it["unit_id"],
                    quantity=it["quantity"],
                    expiry_date=it["expiry_date"],
                    batch_number=it["batch_number"],
                    purchase_invoice_item_id=pi_item.id,
                )
                session.add(batch)
                session.flush()

                movement = InventoryMovement(
                    product_id=it["product_id"],
                    unit_id=it["unit_id"],
                    quantity=it["quantity"],
                    movement_type="in",
                    reference_type="purchase",
                    reference_id=invoice.id,
                    batch_id=batch.id,
                )
                session.add(movement)

            # تحديث رصيد المورد إذا كان الشراء آجل
            if payment_method in ("debt", "mixed"):
                supplier.account_balance += net_total

            session.flush()
            session.refresh(invoice)
            return invoice
