"""
خدمة المبيعات
Sales service - create invoice, deduct stock, update customer debt
"""
from decimal import Decimal

from src.core.database import get_session
from src.core.session_state import SessionState
from src.models.inventory import InventoryMovement, StockBatch
from src.models.sale import SalesInvoice, SalesInvoiceItem
from src.models.shift import CashierShift
from src.repositories.sales_repository import SalesRepository
from src.repositories.shift_repository import ShiftRepository
from src.services.customer_service import CustomerService


class SalesServiceError(Exception):
    """خطأ في خدمة المبيعات."""
    pass


def _get_product_price(product, unit_id: int) -> Decimal:
    """الحصول على سعر البيع للمنتج بالوحدة."""
    if product.base_unit_id == unit_id:
        return product.sale_price
    for pu in product.units or []:
        if pu.unit_id == unit_id:
            return pu.sale_price
    return product.sale_price


class SalesService:
    """خدمة المبيعات ونقاط البيع."""

    @staticmethod
    def find_by_barcode(barcode: str) -> tuple[object | None, int | None, Decimal]:
        """
        البحث عن منتج بالباركود.
        يُرجع (product, unit_id, sale_price) أو (None, None, 0).
        """
        with get_session() as session:
            repo = SalesRepository(session)
            product, unit_id = repo.find_product_by_barcode(barcode)
            if not product:
                return None, None, Decimal("0")
            price = _get_product_price(product, unit_id)
            return product, unit_id, price

    @staticmethod
    def get_invoice(invoice_id: int) -> SalesInvoice | None:
        """جلب فاتورة مبيعات بالمعرف."""
        with get_session() as session:
            return SalesRepository(session).get_invoice_by_id(invoice_id)

    @staticmethod
    def get_available_stock(product_id: int, unit_id: int) -> Decimal:
        """جلب الكمية المتاحة من المنتج بالوحدة."""
        with get_session() as session:
            batches = SalesRepository(session).get_available_batches(product_id, unit_id)
            return sum(qty for _, qty in batches)

    @staticmethod
    def create_sale(
        items: list[dict],
        payment_method: str,
        customer_id: int | None = None,
        shift_id: int | None = None,
    ) -> SalesInvoice:
        """
        إنشاء فاتورة مبيعات.
        items: [{product_id, unit_id, quantity, unit_price}]
        payment_method: 'cash' | 'debt'
        """
        if not items:
            raise SalesServiceError("السلة فارغة. أضف منتجات أولاً.")

        user = SessionState.get_user()
        if not user:
            raise SalesServiceError("يجب تسجيل الدخول أولاً.")

        if payment_method == "debt" and not customer_id:
            raise SalesServiceError("يجب اختيار عميل للمبيع الآجل.")

        with get_session() as session:
            sales_repo = SalesRepository(session)
            shift_repo = ShiftRepository(session)

            shift = shift_repo.get_open_shift(user.id)
            if not shift and shift_id:
                shift = session.get(CashierShift, shift_id)
            if not shift:
                shift = shift_repo.create_shift(user.id, 0)

            invoice_number = sales_repo.get_next_invoice_number()
            total = Decimal("0")
            invoice_items_data = []

            for item in items:
                qty = Decimal(str(item["quantity"]))
                unit_price = Decimal(str(item["unit_price"]))
                if qty <= 0:
                    continue
                item_total = qty * unit_price
                total += item_total
                invoice_items_data.append({
                    "product_id": item["product_id"],
                    "unit_id": item["unit_id"],
                    "quantity": qty,
                    "unit_price": unit_price,
                    "total": item_total,
                })

            if not invoice_items_data:
                raise SalesServiceError("السلة فارغة. أضف منتجات أولاً.")

            net_total = total

            invoice = SalesInvoice(
                invoice_number=invoice_number,
                customer_id=customer_id,
                cashier_id=user.id,
                shift_id=shift.id,
                total=total,
                discount=Decimal("0"),
                tax=Decimal("0"),
                net_total=net_total,
                payment_method=payment_method,
            )
            session.add(invoice)
            session.flush()

            for it in invoice_items_data:
                batches = sales_repo.get_available_batches(it["product_id"], it["unit_id"])
                remaining = it["quantity"]
                first_batch_id = None

                for batch, avail in batches:
                    if remaining <= 0:
                        break
                    deduct = min(remaining, avail)
                    if deduct <= 0:
                        continue
                    if first_batch_id is None:
                        first_batch_id = batch.id
                    batch.quantity -= deduct
                    remaining -= deduct
                    session.add(InventoryMovement(
                        product_id=it["product_id"],
                        unit_id=it["unit_id"],
                        quantity=-deduct,
                        movement_type="out",
                        reference_type="sale",
                        reference_id=invoice.id,
                        batch_id=batch.id,
                    ))

                if remaining > 0:
                    from src.models.product import Product
                    p = session.get(Product, it["product_id"])
                    name = p.name_ar if p else ""
                    raise SalesServiceError(
                        f"الكمية غير كافية للمنتج: {name}. المطلوب: {it['quantity']}، المتاح: {it['quantity'] - remaining}"
                    )

                session.add(SalesInvoiceItem(
                    invoice_id=invoice.id,
                    product_id=it["product_id"],
                    unit_id=it["unit_id"],
                    quantity=it["quantity"],
                    unit_price=it["unit_price"],
                    discount=Decimal("0"),
                    total=it["total"],
                    batch_id=first_batch_id,
                ))

            if payment_method == "debt" and customer_id:
                from src.repositories.customer_repository import CustomerRepository
                customer = CustomerRepository(session).get_customer_by_id(customer_id)
                if customer:
                    customer.debt_balance += net_total

            session.flush()
            session.refresh(invoice)
            return invoice
