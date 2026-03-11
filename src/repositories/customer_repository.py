"""
مستودع العملاء
Customer repository - data access for customers and debt
"""
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from src.models.party import Customer, DebtPayment
from src.models.sale import SalesInvoice


class CustomerRepository:
    """الوصول لبيانات العملاء."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def search_customers(
        self,
        query: str = "",
        include_inactive: bool = False,
    ) -> list[Customer]:
        """البحث عن العملاء بالاسم أو الهاتف."""
        stmt = select(Customer).order_by(Customer.name)

        if not include_inactive:
            stmt = stmt.where(Customer.is_active == True)

        if query and query.strip():
            q = query.strip()
            stmt = stmt.where(
                or_(
                    Customer.name.ilike(f"%{q}%"),
                    Customer.phone.ilike(f"%{q}%"),
                )
            )

        return list(self.session.scalars(stmt).all())

    def get_customer_by_id(self, customer_id: int) -> Customer | None:
        """جلب عميل بالمعرف."""
        stmt = select(Customer).where(Customer.id == customer_id)
        return self.session.scalars(stmt).first()

    def get_debt_sales(self, customer_id: int) -> list[SalesInvoice]:
        """جلب فواتير المبيعات الآجلة للعميل."""
        stmt = (
            select(SalesInvoice)
            .where(SalesInvoice.customer_id == customer_id)
            .where(SalesInvoice.payment_method.in_(["debt", "mixed"]))
            .order_by(SalesInvoice.created_at)
        )
        return list(self.session.scalars(stmt).all())

    def get_debt_payments(self, customer_id: int) -> list[DebtPayment]:
        """جلب مدفوعات الديون للعميل."""
        stmt = (
            select(DebtPayment)
            .where(DebtPayment.customer_id == customer_id)
            .order_by(DebtPayment.payment_date, DebtPayment.created_at)
        )
        return list(self.session.scalars(stmt).all())
