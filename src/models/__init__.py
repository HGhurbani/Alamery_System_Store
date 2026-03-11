"""
تصدير جميع النماذج - يجب استيرادها قبل init_db
All models - must be imported before database initialization
"""
from src.models.user import Permission, Role, User
from src.models.product import Category, Product, ProductBarcode, ProductUnit, Unit
from src.models.party import Customer, DebtPayment, Supplier, SupplierPayment
from src.models.shift import CashierShift
from src.models.sale import SalesInvoice, SalesInvoiceItem
from src.models.purchase import PurchaseInvoice, PurchaseInvoiceItem
from src.models.inventory import StockBatch, InventoryMovement
from src.models.return_ import (
    PurchaseReturn,
    PurchaseReturnItem,
    SalesReturn,
    SalesReturnItem,
)
from src.models.expense import Expense, ExpenseCategory
from src.models.backup import BackupLog
from src.models.settings import ApplicationSetting

__all__ = [
    "Permission",
    "Role",
    "User",
    "Category",
    "Unit",
    "Product",
    "ProductUnit",
    "ProductBarcode",
    "Customer",
    "DebtPayment",
    "Supplier",
    "SupplierPayment",
    "CashierShift",
    "SalesInvoice",
    "SalesInvoiceItem",
    "PurchaseInvoice",
    "PurchaseInvoiceItem",
    "StockBatch",
    "InventoryMovement",
    "SalesReturn",
    "SalesReturnItem",
    "PurchaseReturn",
    "PurchaseReturnItem",
    "ExpenseCategory",
    "Expense",
    "BackupLog",
    "ApplicationSetting",
]
