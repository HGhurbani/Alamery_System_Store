"""
خدمة مرتجعات المبيعات
Sales return service - create return, reverse stock, adjust customer account
"""
from decimal import Decimal

from src.core.database import get_session
from src.core.session_state import SessionState
from src.models.inventory import InventoryMovement, StockBatch
from src.models.return_ import SalesReturn, SalesReturnItem
from src.repositories.customer_repository import CustomerRepository
from src.repositories.sales_repository import SalesRepository
from src.repositories.sales_return_repository import SalesReturnRepository
from src.repositories.shift_repository import ShiftRepository


class SalesReturnServiceError(Exception):
    """خطأ في خدمة مرتجعات المبيعات."""
    pass


# أنواع المرتجع
RETURN_TYPE_CASH_REFUND = "cash_refund"  # استرداد نقدي
RETURN_TYPE_TO_ACCOUNT = "return_to_account"  # إرجاع لحساب العميل
RETURN_TYPE_REPLACEMENT = "replacement"  # استبدال منتج


class SalesReturnService:
    """خدمة مرتجعات المبيعات."""

    @staticmethod
    def get_invoices_for_return(limit: int = 100):
        """جلب فواتير المبيعات لاختيار مرتجع منها."""
        with get_session() as session:
            return SalesReturnRepository(session).get_sales_invoices_for_return(limit)

    @staticmethod
    def get_invoice(invoice_id: int):
        """جلب فاتورة مبيعات بالمعرف."""
        with get_session() as session:
            return SalesReturnRepository(session).get_invoice_by_id(invoice_id)

    @staticmethod
    def create_sales_return(
        items: list[dict],
        return_type: str,
        sales_invoice_id: int | None = None,
        customer_id: int | None = None,
        notes: str | None = None,
    ) -> SalesReturn:
        """
        إنشاء مرتجع مبيعات.
        items: [{product_id, unit_id, quantity, unit_price, batch_id?}]
        return_type: cash_refund | return_to_account | replacement
        """
        if not items:
            raise SalesReturnServiceError("لا توجد بنود في المرتجع.")

        if return_type == RETURN_TYPE_TO_ACCOUNT and not customer_id:
            raise SalesReturnServiceError("يجب اختيار عميل لمرتجع الإرجاع للحساب.")

        user = SessionState.get_user()
        if not user:
            raise SalesReturnServiceError("يجب تسجيل الدخول أولاً.")

        with get_session() as session:
            ret_repo = SalesReturnRepository(session)
            sales_repo = SalesRepository(session)
            shift_repo = ShiftRepository(session)

            shift = shift_repo.get_open_shift(user.id)
            shift_id = shift.id if shift else None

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
                    "product_id": item["product_id"],
                    "unit_id": item["unit_id"],
                    "quantity": qty,
                    "unit_price": unit_price,
                    "batch_id": item.get("batch_id"),
                })

            if not items_data:
                raise SalesReturnServiceError("لا توجد بنود صالحة في المرتجع.")

            net_total = total

            ret = SalesReturn(
                return_number=return_number,
                sales_invoice_id=sales_invoice_id,
                return_type=return_type,
                customer_id=customer_id,
                cashier_id=user.id,
                shift_id=shift_id,
                total=total,
                discount=Decimal("0"),
                tax=Decimal("0"),
                net_total=net_total,
                notes=notes.strip() if notes else None,
            )
            session.add(ret)
            session.flush()

            for it in items_data:
                # إعادة الكمية للمخزون (عكس الخصم)
                batch_id = it.get("batch_id")
                if batch_id:
                    batch = session.get(StockBatch, batch_id)
                    if batch:
                        batch.quantity += it["quantity"]
                        session.add(InventoryMovement(
                            product_id=it["product_id"],
                            unit_id=it["unit_id"],
                            quantity=it["quantity"],
                            movement_type="in",
                            reference_type="return_sale",
                            reference_id=ret.id,
                            batch_id=batch.id,
                        ))
                else:
                    # لا توجد دفعة أصلية - إنشاء دفعة جديدة للمرتجع
                    new_batch = StockBatch(
                        product_id=it["product_id"],
                        unit_id=it["unit_id"],
                        quantity=it["quantity"],
                    )
                    session.add(new_batch)
                    session.flush()
                    session.add(InventoryMovement(
                        product_id=it["product_id"],
                        unit_id=it["unit_id"],
                        quantity=it["quantity"],
                        movement_type="in",
                        reference_type="return_sale",
                        reference_id=ret.id,
                        batch_id=new_batch.id,
                    ))
                    batch_id = new_batch.id

                session.add(SalesReturnItem(
                    return_id=ret.id,
                    product_id=it["product_id"],
                    unit_id=it["unit_id"],
                    quantity=it["quantity"],
                    unit_price=it["unit_price"],
                    discount=Decimal("0"),
                    total=it["quantity"] * it["unit_price"],
                    batch_id=batch_id,
                ))

            if return_type == RETURN_TYPE_TO_ACCOUNT and customer_id:
                customer = CustomerRepository(session).get_customer_by_id(customer_id)
                if customer:
                    customer.debt_balance -= net_total
                    if customer.debt_balance < 0:
                        customer.debt_balance = Decimal("0")

            session.flush()
            session.refresh(ret)
            return ret
