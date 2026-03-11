"""
خدمة مرتجعات المشتريات
Purchase return service - create return, reverse stock, adjust supplier account
"""
from decimal import Decimal

from src.core.database import get_session
from src.models.inventory import InventoryMovement
from src.models.purchase import PurchaseInvoice
from src.models.return_ import PurchaseReturn, PurchaseReturnItem
from src.repositories.purchase_return_repository import PurchaseReturnRepository
from src.repositories.supplier_repository import SupplierRepository


class PurchaseReturnServiceError(Exception):
    """خطأ في خدمة مرتجعات المشتريات."""
    pass


class PurchaseReturnService:
    """خدمة مرتجعات المشتريات."""

    @staticmethod
    def get_invoices_for_return(limit: int = 100) -> list[PurchaseInvoice]:
        """جلب فواتير المشتريات لاختيار مرتجع منها."""
        with get_session() as session:
            return PurchaseReturnRepository(session).get_purchase_invoices_for_return(limit)

    @staticmethod
    def get_invoice(invoice_id: int) -> PurchaseInvoice | None:
        """جلب فاتورة مشتريات بالمعرف."""
        with get_session() as session:
            return PurchaseReturnRepository(session).get_invoice_by_id(invoice_id)

    @staticmethod
    def create_purchase_return(
        purchase_invoice_id: int,
        items: list[dict],
        notes: str | None = None,
    ) -> PurchaseReturn:
        """
        إنشاء مرتجع مشتريات.
        items: [{purchase_invoice_item_id, product_id, unit_id, quantity, unit_price}]
        """
        if not items:
            raise PurchaseReturnServiceError("لا توجد بنود في المرتجع.")

        with get_session() as session:
            ret_repo = PurchaseReturnRepository(session)
            supplier_repo = SupplierRepository(session)

            invoice = ret_repo.get_invoice_by_id(purchase_invoice_id)
            if not invoice:
                raise PurchaseReturnServiceError("فاتورة المشتريات غير موجودة.")

            return_number = ret_repo.get_next_return_number()
            total = Decimal("0")
            items_data = []

            for item in items:
                qty = Decimal(str(item["quantity"]))
                unit_price = Decimal(str(item["unit_price"]))
                if qty <= 0:
                    continue
                item_total = qty * unit_price
                total += item_total
                items_data.append({
                    "purchase_invoice_item_id": item.get("purchase_invoice_item_id"),
                    "product_id": item["product_id"],
                    "unit_id": item["unit_id"],
                    "quantity": qty,
                    "unit_price": unit_price,
                })

            if not items_data:
                raise PurchaseReturnServiceError("لا توجد بنود صالحة في المرتجع.")

            net_total = total

            ret = PurchaseReturn(
                return_number=return_number,
                purchase_invoice_id=purchase_invoice_id,
                total=total,
                discount=Decimal("0"),
                tax=Decimal("0"),
                net_total=net_total,
                notes=notes.strip() if notes else None,
            )
            session.add(ret)
            session.flush()

            for it in items_data:
                batch = None
                if it.get("purchase_invoice_item_id"):
                    batch = ret_repo.get_batch_for_purchase_item(it["purchase_invoice_item_id"])

                if not batch:
                    # البحث عن دفعة مرتبطة بأي بند من الفاتورة لنفس المنتج والوحدة
                    for pi_item in invoice.items:
                        if pi_item.product_id == it["product_id"] and pi_item.unit_id == it["unit_id"]:
                            batch = ret_repo.get_batch_for_purchase_item(pi_item.id)
                            break

                if not batch:
                    raise PurchaseReturnServiceError(
                        f"لم يتم العثور على دفعة مخزون للمنتج (معرف {it['product_id']}) من فاتورة المشتريات."
                    )

                deduct = min(it["quantity"], batch.quantity)
                if deduct <= 0:
                    raise PurchaseReturnServiceError(
                        f"الكمية غير كافية في المخزون للمنتج (معرف {it['product_id']})."
                    )
                if deduct < it["quantity"]:
                    raise PurchaseReturnServiceError(
                        f"الكمية المراد إرجاعها ({it['quantity']}) أكبر من المتاح في الدفعة ({batch.quantity})."
                    )

                batch.quantity -= deduct
                session.add(InventoryMovement(
                    product_id=it["product_id"],
                    unit_id=it["unit_id"],
                    quantity=-deduct,
                    movement_type="out",
                    reference_type="return_purchase",
                    reference_id=ret.id,
                    batch_id=batch.id,
                ))

                session.add(PurchaseReturnItem(
                    return_id=ret.id,
                    product_id=it["product_id"],
                    unit_id=it["unit_id"],
                    quantity=deduct,
                    unit_price=it["unit_price"],
                    discount=Decimal("0"),
                    total=deduct * it["unit_price"],
                    batch_id=batch.id,
                ))

            supplier = supplier_repo.get_supplier_by_id(invoice.supplier_id)
            if supplier:
                supplier.account_balance -= net_total
                if supplier.account_balance < 0:
                    supplier.account_balance = Decimal("0")

            session.flush()
            session.refresh(ret)
            return ret
