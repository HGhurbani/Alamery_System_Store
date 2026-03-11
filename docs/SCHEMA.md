# مخطط قاعدة البيانات - بقالة العامري

## نظرة عامة

| المجموعة | الجداول |
|----------|---------|
| المستخدمون | roles, permissions, role_permission, users |
| المنتجات | categories, units, products, product_units, product_barcodes |
| المخزون | stock_batches, inventory_movements |
| الأطراف | customers, suppliers |
| المبيعات | sales_invoices, sales_invoice_items |
| المشتريات | purchase_invoices, purchase_invoice_items |
| المرتجعات | sales_returns, sales_return_items, purchase_returns, purchase_return_items |
| المصروفات | expense_categories, expenses |
| الورديات | cashier_shifts |
| النظام | backup_logs, application_settings |

## العلاقات الرئيسية

```
User ──► Role ──► Permissions (many-to-many)
Product ──► Category, Unit, ProductUnit, ProductBarcode
StockBatch ──► Product, Unit (expiry tracking)
SalesInvoice ──► Customer?, User, CashierShift, SalesInvoiceItem[]
PurchaseInvoice ──► Supplier, PurchaseInvoiceItem[]
SalesReturn ──► SalesInvoice?, Customer?, User
  - return_type: cash_refund | return_to_account | replacement
PurchaseReturn ──► PurchaseInvoice
Expense ──► ExpenseCategory, User?
CashierShift ──► User
```

## تتبع الصلاحية (FIFO)

- `stock_batches`: دفعات المخزون مع `expiry_date` و `batch_number`
- `inventory_movements`: سجل كل حركة مع `reference_type` و `reference_id`
- `sales_invoice_items.batch_id`: ربط البند بالدفعة المباعة
