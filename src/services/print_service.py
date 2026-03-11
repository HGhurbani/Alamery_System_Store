"""
خدمة الطباعة
Print service - receipt generation and printing
"""
import html
from datetime import datetime

from config.settings import APP_NAME, STORE_ADDRESS

from src.services.settings_service import SettingKey, SettingsService


def _esc(s) -> str:
    """تهريب النص لعرض آمن في HTML."""
    return html.escape(str(s)) if s is not None else ""


def build_receipt_html(invoice_data: dict) -> str:
    """
    بناء HTML للإيصال الحراري (80mm).
    invoice_data: {
        store_name, store_address, invoice_number, cashier_name,
        customer_name, customer_balance, items, total, paid, date_time
    }
    """
    store_name = _esc(invoice_data.get("store_name", APP_NAME))
    store_address = _esc(invoice_data.get("store_address", STORE_ADDRESS or ""))
    invoice_number = _esc(invoice_data.get("invoice_number", ""))
    cashier_name = _esc(invoice_data.get("cashier_name", ""))
    customer_name = _esc(invoice_data.get("customer_name", ""))
    customer_balance = invoice_data.get("customer_balance")
    items = invoice_data.get("items", [])
    total = invoice_data.get("total", "0")
    paid = invoice_data.get("paid", "0")
    date_time = invoice_data.get("date_time", "")

    # جدول بسيط متوافق مع QTextDocument
    width = "280"
    lines = [
        f'<table width="{width}" cellpadding="2" cellspacing="0" dir="rtl" style="font-family: Arial; font-size: 12px;">',
        f'<tr><td align="center" style="font-size: 16px; font-weight: bold;">{store_name}</td></tr>',
    ]
    if store_address:
        lines.append(f'<tr><td align="center" style="font-size: 10px;">{store_address}</td></tr>')
    lines.extend([
        '<tr><td><hr></td></tr>',
        f'<tr><td>رقم الفاتورة: {invoice_number}</td></tr>',
        f'<tr><td>الكاشير: {cashier_name}</td></tr>',
        f'<tr><td>التاريخ: {date_time}</td></tr>',
    ])
    if customer_name:
        lines.append(f'<tr><td>العميل: {customer_name}</td></tr>')
    lines.append('<tr><td><hr></td></tr>')

    for item in items:
        name = _esc(item.get("name", ""))
        qty = item.get("quantity", 0)
        price = float(item.get("price", 0))
        row_total = float(item.get("total", 0))
        lines.append(
            f'<tr><td>{name} x {qty} @ {price:.2f}</td><td align="right">{row_total:.2f}</td></tr>'
        )

    footer_text = invoice_data.get("receipt_footer") or SettingsService.get(SettingKey.RECEIPT_FOOTER) or "شكراً لزيارتكم"
    lines.extend([
        '<tr><td><hr></td></tr>',
        f'<tr><td><b>الإجمالي:</b></td><td align="right"><b>{total}</b></td></tr>',
        f'<tr><td>المدفوع:</td><td align="right">{paid}</td></tr>',
    ])
    if customer_name and customer_balance is not None:
        bal_str = f"{float(customer_balance):.2f}"
        lines.append(
            f'<tr><td>رصيد العميل:</td><td align="right">{bal_str}</td></tr>'
        )
    lines.extend([
        '<tr><td><hr></td></tr>',
        f'<tr><td align="center" style="font-size: 10px;">{_esc(footer_text)}</td></tr>',
        '</table>',
    ])
    return "\n".join(lines)


def invoice_to_receipt_data(invoice) -> dict:
    """تحويل فاتورة مبيعات لبيانات الإيصال."""
    if not invoice:
        return {}
    dt = invoice.created_at or datetime.now()
    date_time = dt.strftime("%Y-%m-%d %H:%M") if hasattr(dt, "strftime") else str(dt)

    items = []
    for it in invoice.items or []:
        item_total = float(it.total) if it.total else 0
        items.append({
            "name": it.product.name_ar if it.product else "",
            "quantity": it.quantity,
            "price": float(it.unit_price) if it.unit_price else 0,
            "total": item_total,
        })

    net_total = float(invoice.net_total) if invoice.net_total else 0
    paid = net_total if invoice.payment_method in ("cash", "mixed") else 0
    customer_balance = None
    customer_name = ""
    if invoice.customer:
        customer_name = invoice.customer.name or ""
        customer_balance = float(invoice.customer.debt_balance) if invoice.customer.debt_balance else 0

    store_name = SettingsService.get(SettingKey.STORE_NAME) or APP_NAME
    store_address = SettingsService.get(SettingKey.STORE_ADDRESS) or STORE_ADDRESS or ""
    receipt_footer = SettingsService.get(SettingKey.RECEIPT_FOOTER) or "شكراً لزيارتكم"
    return {
        "store_name": store_name,
        "store_address": store_address,
        "receipt_footer": receipt_footer,
        "invoice_number": invoice.invoice_number or "",
        "cashier_name": invoice.cashier.full_name if invoice.cashier else "",
        "customer_name": customer_name,
        "customer_balance": customer_balance,
        "items": items,
        "total": f"{net_total:.2f}",
        "paid": f"{paid:.2f}",
        "date_time": date_time,
    }
