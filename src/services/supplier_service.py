"""
خدمة الموردين
Supplier service - business logic for suppliers
"""
from datetime import date
from decimal import Decimal

from src.core.database import get_session
from src.core.session_state import SessionState
from src.models.party import Supplier, SupplierPayment
from src.models.purchase import PurchaseInvoice
from src.repositories.supplier_repository import SupplierRepository


class SupplierServiceError(Exception):
    """خطأ في خدمة الموردين."""
    pass


class SupplierService:
    """خدمة إدارة الموردين."""

    @staticmethod
    def search_suppliers(
        query: str = "",
        include_inactive: bool = False,
    ) -> list[Supplier]:
        """البحث عن الموردين."""
        with get_session() as session:
            return SupplierRepository(session).search_suppliers(
                query=query,
                include_inactive=include_inactive,
            )

    @staticmethod
    def get_supplier(supplier_id: int) -> Supplier | None:
        """جلب مورد بالمعرف."""
        with get_session() as session:
            return SupplierRepository(session).get_supplier_by_id(supplier_id)

    @staticmethod
    def create_supplier(
        name: str,
        phone: str | None = None,
        address: str | None = None,
        notes: str | None = None,
    ) -> Supplier:
        """إنشاء مورد جديد."""
        name = name.strip()
        if not name:
            raise SupplierServiceError("يرجى إدخال اسم المورد.")

        with get_session() as session:
            supplier = Supplier(
                name=name,
                phone=phone.strip() if phone else None,
                address=address.strip() if address else None,
                account_balance=Decimal("0"),
                notes=notes.strip() if notes else None,
            )
            session.add(supplier)
            session.flush()
            session.refresh(supplier)
            return supplier

    @staticmethod
    def update_supplier(
        supplier_id: int,
        name: str,
        phone: str | None = None,
        address: str | None = None,
        is_active: bool = True,
        notes: str | None = None,
    ) -> Supplier:
        """تحديث مورد."""
        name = name.strip()
        if not name:
            raise SupplierServiceError("يرجى إدخال اسم المورد.")

        with get_session() as session:
            supplier = SupplierRepository(session).get_supplier_by_id(supplier_id)
            if not supplier:
                raise SupplierServiceError("المورد غير موجود.")

            supplier.name = name
            supplier.phone = phone.strip() if phone else None
            supplier.address = address.strip() if address else None
            supplier.is_active = is_active
            supplier.notes = notes.strip() if notes else None

            session.flush()
            session.refresh(supplier)
            return supplier

    @staticmethod
    def register_supplier_payment(
        supplier_id: int,
        amount: Decimal | float,
        payment_date: date | None = None,
        notes: str | None = None,
    ) -> SupplierPayment:
        """تسجيل دفعة للمورد."""
        amount = Decimal(str(amount))
        if amount <= 0:
            raise SupplierServiceError("يرجى إدخال مبلغ أكبر من صفر.")

        with get_session() as session:
            supplier = SupplierRepository(session).get_supplier_by_id(supplier_id)
            if not supplier:
                raise SupplierServiceError("المورد غير موجود.")

            if amount > supplier.account_balance:
                raise SupplierServiceError(
                    f"المبلغ المدخل ({amount}) أكبر من الرصيد المستحق للمورد ({supplier.account_balance})."
                )

            payment_date = payment_date or date.today()
            user = SessionState.get_user()

            payment = SupplierPayment(
                supplier_id=supplier_id,
                amount=amount,
                payment_date=payment_date,
                notes=notes.strip() if notes else None,
                created_by_id=user.id if user else None,
            )
            session.add(payment)
            session.flush()

            supplier.account_balance -= amount
            session.flush()
            session.refresh(payment)
            return payment

    @staticmethod
    def get_statement(supplier_id: int) -> list[dict]:
        """كشف حساب المورد."""
        with get_session() as session:
            supplier = SupplierRepository(session).get_supplier_by_id(supplier_id)
            if not supplier:
                return []

            repo = SupplierRepository(session)
            invoices = repo.get_purchase_invoices(supplier_id)
            payments = repo.get_supplier_payments(supplier_id)

            transactions = []
            for inv in invoices:
                transactions.append({
                    "type": "purchase",
                    "date": inv.created_at.date() if inv.created_at else None,
                    "datetime": inv.created_at,
                    "description": f"فاتورة #{inv.invoice_number}",
                    "debit": inv.net_total,
                    "credit": Decimal("0"),
                    "reference_id": inv.id,
                })
            for pay in payments:
                desc = "دفعة للمورد" + (f" - {pay.notes}" if pay.notes else "")
                transactions.append({
                    "type": "payment",
                    "date": pay.payment_date,
                    "datetime": pay.created_at,
                    "description": desc,
                    "debit": Decimal("0"),
                    "credit": pay.amount,
                    "reference_id": pay.id,
                })

            def _sort_key(t):
                d = t["date"]
                dt = t.get("datetime")
                return (d, dt if dt else d)

            transactions.sort(key=_sort_key)

            balance = Decimal("0")
            for t in transactions:
                balance += t["debit"] - t["credit"]
                t["balance"] = balance

            return transactions
