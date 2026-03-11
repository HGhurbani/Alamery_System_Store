"""
خدمة العملاء
Customer service - business logic for customers and debt
"""
from datetime import date
from decimal import Decimal

from src.core.database import get_session
from src.core.session_state import SessionState
from src.models.party import Customer, DebtPayment
from src.models.sale import SalesInvoice
from src.repositories.customer_repository import CustomerRepository


class CustomerServiceError(Exception):
    """خطأ في خدمة العملاء."""
    pass


class CustomerService:
    """خدمة إدارة العملاء والديون."""

    @staticmethod
    def search_customers(
        query: str = "",
        include_inactive: bool = False,
    ) -> list[Customer]:
        """البحث عن العملاء."""
        with get_session() as session:
            return CustomerRepository(session).search_customers(
                query=query,
                include_inactive=include_inactive,
            )

    @staticmethod
    def get_customer(customer_id: int) -> Customer | None:
        """جلب عميل بالمعرف."""
        with get_session() as session:
            return CustomerRepository(session).get_customer_by_id(customer_id)

    @staticmethod
    def create_customer(
        name: str,
        phone: str | None = None,
        address: str | None = None,
        credit_limit: Decimal | float = 0,
        notes: str | None = None,
    ) -> Customer:
        """إنشاء عميل جديد."""
        name = name.strip()
        if not name:
            raise CustomerServiceError("يرجى إدخال اسم العميل.")

        with get_session() as session:
            customer = Customer(
                name=name,
                phone=phone.strip() if phone else None,
                address=address.strip() if address else None,
                credit_limit=Decimal(str(credit_limit)),
                debt_balance=Decimal("0"),
                notes=notes.strip() if notes else None,
            )
            session.add(customer)
            session.flush()
            session.refresh(customer)
            return customer

    @staticmethod
    def update_customer(
        customer_id: int,
        name: str,
        phone: str | None = None,
        address: str | None = None,
        credit_limit: Decimal | float = 0,
        is_active: bool = True,
        notes: str | None = None,
    ) -> Customer:
        """تحديث عميل."""
        name = name.strip()
        if not name:
            raise CustomerServiceError("يرجى إدخال اسم العميل.")

        with get_session() as session:
            customer = CustomerRepository(session).get_customer_by_id(customer_id)
            if not customer:
                raise CustomerServiceError("العميل غير موجود.")

            customer.name = name
            customer.phone = phone.strip() if phone else None
            customer.address = address.strip() if address else None
            customer.credit_limit = Decimal(str(credit_limit))
            customer.is_active = is_active
            customer.notes = notes.strip() if notes else None

            session.flush()
            session.refresh(customer)
            return customer

    @staticmethod
    def register_debt_payment(
        customer_id: int,
        amount: Decimal | float,
        payment_date: date | None = None,
        notes: str | None = None,
    ) -> DebtPayment:
        """تسجيل سداد دين."""
        amount = Decimal(str(amount))
        if amount <= 0:
            raise CustomerServiceError("يرجى إدخال مبلغ أكبر من صفر.")

        with get_session() as session:
            customer = CustomerRepository(session).get_customer_by_id(customer_id)
            if not customer:
                raise CustomerServiceError("العميل غير موجود.")

            if amount > customer.debt_balance:
                raise CustomerServiceError(
                    f"المبلغ المدخل ({amount}) أكبر من الرصيد المدين ({customer.debt_balance})."
                )

            payment_date = payment_date or date.today()
            user = SessionState.get_user()

            payment = DebtPayment(
                customer_id=customer_id,
                amount=amount,
                payment_date=payment_date,
                notes=notes.strip() if notes else None,
                created_by_id=user.id if user else None,
            )
            session.add(payment)
            session.flush()

            customer.debt_balance -= amount
            session.flush()
            session.refresh(payment)
            return payment

    @staticmethod
    def add_debt_sale(customer_id: int, amount: Decimal) -> None:
        """
        إضافة مبلغ دين للعميل (يُستدعى عند إتمام مبيع آجل).
        """
        with get_session() as session:
            customer = CustomerRepository(session).get_customer_by_id(customer_id)
            if not customer:
                raise CustomerServiceError("العميل غير موجود.")
            customer.debt_balance += amount
            session.flush()

    @staticmethod
    def check_credit_limit(customer_id: int, additional_debt: Decimal) -> tuple[bool, str]:
        """
        التحقق من تجاوز حد الائتمان.
        يُرجع (تجاوز الحد، رسالة).
        """
        with get_session() as session:
            customer = CustomerRepository(session).get_customer_by_id(customer_id)
            if not customer:
                return True, "العميل غير موجود."
            new_balance = customer.debt_balance + additional_debt
            if customer.credit_limit <= 0:
                return False, ""
            if new_balance > customer.credit_limit:
                return True, (
                    f"تحذير: الرصيد المدين سيتجاوز حد الائتمان. "
                    f"الرصيد الحالي: {customer.debt_balance}، "
                    f"بعد الإضافة: {new_balance}، "
                    f"حد الائتمان: {customer.credit_limit}."
                )
            return False, ""

    @staticmethod
    def get_statement(customer_id: int) -> list[dict]:
        """
        كشف حساب العميل.
        يُرجع قائمة معاملات: {type, date, description, debit, credit, balance}
        """
        with get_session() as session:
            customer = CustomerRepository(session).get_customer_by_id(customer_id)
            if not customer:
                return []

            repo = CustomerRepository(session)
            debt_sales = repo.get_debt_sales(customer_id)
            debt_payments = repo.get_debt_payments(customer_id)

            # دمج وترتيب حسب التاريخ
            transactions = []
            for inv in debt_sales:
                transactions.append({
                    "type": "debt_sale",
                    "date": inv.created_at.date() if inv.created_at else None,
                    "datetime": inv.created_at,
                    "description": f"فاتورة #{inv.invoice_number}",
                    "debit": inv.net_total,
                    "credit": Decimal("0"),
                    "reference_id": inv.id,
                })
            for pay in debt_payments:
                desc = "سداد دين" + (f" - {pay.notes}" if pay.notes else "")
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

            # حساب الرصيد الجاري
            balance = Decimal("0")
            for t in transactions:
                balance += t["debit"] - t["credit"]
                t["balance"] = balance

            return transactions
