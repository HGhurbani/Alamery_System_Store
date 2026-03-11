"""
مستودع التقارير
Report repository - efficient SQLite queries for all report types
"""
from datetime import date

from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from src.models.expense import Expense, ExpenseCategory
from src.models.inventory import InventoryMovement, StockBatch
from src.models.party import Customer
from src.models.product import Product
from src.models.purchase import PurchaseInvoice, PurchaseInvoiceItem
from src.models.return_ import SalesReturn, SalesReturnItem
from src.models.sale import SalesInvoice, SalesInvoiceItem
from src.models.shift import CashierShift


class ReportRepository:
    """استعلامات التقارير لـ SQLite."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def _date_filter(self, col, date_from: date | None, date_to: date | None):
        """فلتر تاريخي للعمود."""
        cond = True
        if date_from:
            cond = and_(cond, func.date(col) >= date_from)
        if date_to:
            cond = and_(cond, func.date(col) <= date_to)
        return cond

    def daily_sales(self, date_from: date | None, date_to: date | None) -> list[dict]:
        """تقرير المبيعات اليومية."""
        stmt = (
            select(
                func.date(SalesInvoice.created_at).label("date"),
                func.count(SalesInvoice.id).label("invoice_count"),
                func.sum(SalesInvoice.net_total).label("total_sales"),
            )
            .where(self._date_filter(SalesInvoice.created_at, date_from, date_to))
            .group_by(func.date(SalesInvoice.created_at))
            .order_by(func.date(SalesInvoice.created_at).desc())
        )
        rows = self.session.execute(stmt).all()
        return [
            {"date": r.date, "invoice_count": r.invoice_count, "total_sales": r.total_sales}
            for r in rows
        ]

    def profit_report(
        self, date_from: date | None, date_to: date | None
    ) -> list[dict]:
        """تقرير الأرباح - إيرادات وتكلفة وربح."""
        # Sales revenue per day
        sales_stmt = (
            select(
                func.date(SalesInvoice.created_at).label("date"),
                func.sum(SalesInvoice.net_total).label("revenue"),
            )
            .where(self._date_filter(SalesInvoice.created_at, date_from, date_to))
            .group_by(func.date(SalesInvoice.created_at))
        )
        sales_rows = {r.date: r.revenue for r in self.session.execute(sales_stmt).all()}

        # Cost: quantity * purchase_price (تقريب باستخدام سعر الشراء من المنتج)
        cost_stmt = (
            select(
                func.date(SalesInvoice.created_at).label("date"),
                func.sum(SalesInvoiceItem.quantity * Product.purchase_price).label("cost"),
            )
            .select_from(SalesInvoiceItem)
            .join(SalesInvoice, SalesInvoice.id == SalesInvoiceItem.invoice_id)
            .join(Product, Product.id == SalesInvoiceItem.product_id)
            .where(self._date_filter(SalesInvoice.created_at, date_from, date_to))
            .group_by(func.date(SalesInvoice.created_at))
        )
        cost_rows = {r.date: r.cost for r in self.session.execute(cost_stmt).all()}

        # Returns reduce revenue
        returns_stmt = (
            select(
                func.date(SalesReturn.created_at).label("date"),
                func.sum(SalesReturn.net_total).label("returns_total"),
            )
            .where(self._date_filter(SalesReturn.created_at, date_from, date_to))
            .group_by(func.date(SalesReturn.created_at))
        )
        returns_rows = {r.date: r.returns_total for r in self.session.execute(returns_stmt).all()}

        all_dates = sorted(
            set(sales_rows.keys()) | set(cost_rows.keys()) | set(returns_rows.keys()),
            reverse=True,
        )
        return [
            {
                "date": d,
                "revenue": sales_rows.get(d, 0) or 0,
                "returns": returns_rows.get(d, 0) or 0,
                "cost": cost_rows.get(d, 0) or 0,
                "profit": (sales_rows.get(d, 0) or 0)
                - (returns_rows.get(d, 0) or 0)
                - (cost_rows.get(d, 0) or 0),
            }
            for d in all_dates
        ]

    def best_selling_products(
        self, date_from: date | None, date_to: date | None, limit: int = 50
    ) -> list[dict]:
        """أكثر المنتجات مبيعاً."""
        stmt = (
            select(
                Product.name_ar,
                Product.id.label("product_id"),
                func.sum(SalesInvoiceItem.quantity).label("quantity_sold"),
                func.sum(SalesInvoiceItem.total).label("total_revenue"),
            )
            .join(SalesInvoiceItem, SalesInvoiceItem.product_id == Product.id)
            .join(SalesInvoice, SalesInvoice.id == SalesInvoiceItem.invoice_id)
            .where(self._date_filter(SalesInvoice.created_at, date_from, date_to))
            .group_by(Product.id)
            .order_by(func.sum(SalesInvoiceItem.quantity).desc())
            .limit(limit)
        )
        return [
            {
                "product_name": r.name_ar,
                "product_id": r.product_id,
                "quantity_sold": r.quantity_sold,
                "total_revenue": r.total_revenue,
            }
            for r in self.session.execute(stmt).all()
        ]

    def stock_movement(
        self, date_from: date | None, date_to: date | None, limit: int = 500
    ) -> list[dict]:
        """حركات المخزون."""
        type_labels = {
            "sale": "مبيع",
            "purchase": "شراء",
            "return_sale": "مرتجع مبيع",
            "return_purchase": "مرتجع شراء",
            "adjustment": "تعديل",
            "expiry": "انتهاء صلاحية",
        }
        stmt = (
            select(
                InventoryMovement.created_at,
                Product.name_ar,
                InventoryMovement.quantity,
                InventoryMovement.movement_type,
                InventoryMovement.reference_type,
            )
            .join(Product, Product.id == InventoryMovement.product_id)
            .where(self._date_filter(InventoryMovement.created_at, date_from, date_to))
            .order_by(InventoryMovement.created_at.desc())
            .limit(limit)
        )
        return [
            {
                "date": r.created_at,
                "product_name": r.name_ar,
                "quantity": r.quantity,
                "movement_type": r.movement_type,
                "reference_type": type_labels.get(r.reference_type, r.reference_type),
            }
            for r in self.session.execute(stmt).all()
        ]

    def debts_report(self) -> list[dict]:
        """تقرير الديون - العملاء المدينون."""
        stmt = (
            select(Customer.id, Customer.name, Customer.phone, Customer.debt_balance)
            .where(Customer.debt_balance > 0)
            .where(Customer.is_active == True)
            .order_by(Customer.debt_balance.desc())
        )
        return [
            {"customer_id": r.id, "name": r.name, "phone": r.phone or "", "debt": r.debt_balance}
            for r in self.session.execute(stmt).all()
        ]

    def purchases_report(
        self, date_from: date | None, date_to: date | None
    ) -> list[dict]:
        """تقرير المشتريات."""
        from src.models.party import Supplier
        stmt = (
            select(
                PurchaseInvoice.invoice_number,
                PurchaseInvoice.created_at,
                PurchaseInvoice.net_total,
                PurchaseInvoice.payment_method,
                Supplier.name.label("supplier_name"),
            )
            .join(Supplier, Supplier.id == PurchaseInvoice.supplier_id)
            .where(self._date_filter(PurchaseInvoice.created_at, date_from, date_to))
            .order_by(PurchaseInvoice.created_at.desc())
        )
        return [
            {
                "invoice_number": r.invoice_number,
                "date": r.created_at,
                "supplier": r.supplier_name,
                "total": r.net_total,
                "payment_method": r.payment_method,
            }
            for r in self.session.execute(stmt).all()
        ]

    def cashier_report(
        self, date_from: date | None, date_to: date | None
    ) -> list[dict]:
        """تقرير الكاشير - مبيعات حسب الكاشير."""
        from src.models.user import User
        stmt = (
            select(
                User.full_name,
                User.id.label("cashier_id"),
                func.count(SalesInvoice.id).label("invoice_count"),
                func.sum(SalesInvoice.net_total).label("total_sales"),
            )
            .join(User, User.id == SalesInvoice.cashier_id)
            .where(self._date_filter(SalesInvoice.created_at, date_from, date_to))
            .group_by(SalesInvoice.cashier_id)
            .order_by(func.sum(SalesInvoice.net_total).desc())
        )
        return [
            {
                "cashier_name": r.full_name,
                "cashier_id": r.cashier_id,
                "invoice_count": r.invoice_count,
                "total_sales": r.total_sales,
            }
            for r in self.session.execute(stmt).all()
        ]

    def near_expiry_products(self, days: int = 30) -> list[dict]:
        """منتجات قريبة من انتهاء الصلاحية."""
        from datetime import timedelta
        expiry_limit = date.today() + timedelta(days=days)
        stmt = (
            select(
                Product.name_ar,
                StockBatch.expiry_date,
                StockBatch.quantity,
                StockBatch.batch_number,
            )
            .join(Product, Product.id == StockBatch.product_id)
            .where(StockBatch.expiry_date.isnot(None))
            .where(StockBatch.expiry_date <= expiry_limit)
            .where(StockBatch.expiry_date >= date.today())
            .where(StockBatch.quantity > 0)
            .order_by(StockBatch.expiry_date.asc())
        )
        return [
            {
                "product_name": r.name_ar,
                "expiry_date": r.expiry_date,
                "quantity": r.quantity,
                "batch_number": r.batch_number or "",
            }
            for r in self.session.execute(stmt).all()
        ]

    def low_quantity_products(self) -> list[dict]:
        """منتجات قليلة الكمية (أقل من الحد الأدنى)."""
        stmt = (
            select(
                Product.name_ar,
                Product.id,
                Product.min_stock,
                func.coalesce(func.sum(StockBatch.quantity), 0).label("current_stock"),
            )
            .outerjoin(StockBatch, and_(StockBatch.product_id == Product.id, StockBatch.quantity > 0))
            .where(Product.is_active == True)
            .order_by(func.coalesce(func.sum(StockBatch.quantity), 0).asc())
            .group_by(Product.id)
        )
        rows = self.session.execute(stmt).all()
        return [
            {
                "product_name": r.name_ar,
                "product_id": r.id,
                "min_stock": r.min_stock,
                "current_stock": r.current_stock,
            }
            for r in rows
            if (r.current_stock or 0) < (r.min_stock or 0)
        ]

    def expenses_report(
        self, date_from: date | None, date_to: date | None
    ) -> list[dict]:
        """تقرير المصروفات."""
        stmt = (
            select(
                Expense.expense_date,
                Expense.amount,
                Expense.description,
                ExpenseCategory.name_ar.label("category_name"),
            )
            .join(ExpenseCategory, ExpenseCategory.id == Expense.category_id)
            .where(self._date_filter(Expense.expense_date, date_from, date_to))
            .order_by(Expense.expense_date.desc())
        )
        return [
            {
                "date": r.expense_date,
                "amount": r.amount,
                "category": r.category_name,
                "description": r.description or "",
            }
            for r in self.session.execute(stmt).all()
        ]

    def shifts_report(
        self, date_from: date | None, date_to: date | None
    ) -> list[dict]:
        """تقرير الورديات."""
        from src.models.user import User
        stmt = (
            select(
                CashierShift.id,
                CashierShift.opened_at,
                CashierShift.closed_at,
                CashierShift.opening_balance,
                CashierShift.expected_balance,
                CashierShift.closing_balance,
                CashierShift.difference,
                CashierShift.status,
                User.full_name.label("cashier_name"),
            )
            .join(User, User.id == CashierShift.cashier_id)
            .where(self._date_filter(CashierShift.opened_at, date_from, date_to))
            .order_by(CashierShift.opened_at.desc())
        )
        return [
            {
                "shift_id": r.id,
                "cashier": r.cashier_name,
                "opened_at": r.opened_at,
                "closed_at": r.closed_at,
                "opening_balance": r.opening_balance,
                "expected_balance": r.expected_balance,
                "closing_balance": r.closing_balance,
                "difference": r.difference,
                "status": r.status,
            }
            for r in self.session.execute(stmt).all()
        ]
