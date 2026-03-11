"""
نافذة التقارير
Reports window - Arabic RTL, date filters, export
"""
import csv
from datetime import date, timedelta

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDateEdit,
    QFileDialog,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QSpinBox,
    QSplitter,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.core.permissions import can_view_profit_reports
from src.services.report_service import ReportService, ReportServiceError
from src.ui.theme import SPACE_MD, SPACE_XL


class ReportsWindow(QMainWindow):
    """نافذة التقارير - جميع أنواع التقارير."""

    def __init__(self, user, parent=None) -> None:
        super().__init__(parent)
        self.user = user
        self.setWindowTitle("التقارير - بقالة العامري")
        self.setMinimumSize(1000, 650)
        self.setup_ui()

    def setup_ui(self) -> None:
        central = QWidget()
        central.setStyleSheet("background-color: #f5f5f5;")
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setSpacing(SPACE_MD)
        layout.setContentsMargins(SPACE_XL, SPACE_XL, SPACE_XL, SPACE_MD)

        # القائمة الجانبية
        self.menu_list = QListWidget()
        self.menu_list.setMaximumWidth(220)
        reports = [
            ("daily_sales", "المبيعات اليومية"),
            ("profit", "تقرير الأرباح"),
            ("best_selling", "أكثر المنتجات مبيعاً"),
            ("stock_movement", "حركات المخزون"),
            ("debts", "تقرير الديون"),
            ("purchases", "تقرير المشتريات"),
            ("cashier", "تقرير الكاشير"),
            ("near_expiry", "قريبة من انتهاء الصلاحية"),
            ("low_quantity", "منتجات قليلة الكمية"),
            ("expenses", "تقرير المصروفات"),
            ("shifts", "تقرير الورديات"),
        ]
        self.report_keys = []
        self.stacked = QStackedWidget()
        self.tables = {}
        for key, label in reports:
            if key == "profit" and not can_view_profit_reports(self.user):
                continue
            self.report_keys.append(key)
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, key)
            self.menu_list.addItem(item)
            table = QTableWidget()
            table.setAlternatingRowColors(True)
            table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectItems)
            self.tables[key] = table
            self.stacked.addWidget(table)
        self.menu_list.currentRowChanged.connect(self._on_report_changed)
        layout.addWidget(self.menu_list)

        # المحتوى
        right = QVBoxLayout()
        filters_group = QGroupBox("فلتر التاريخ")
        filters_layout = QFormLayout(filters_group)
        self.date_from = QDateEdit()
        self.date_from.setCalendarPopup(True)
        self.date_from.setDate(date.today() - timedelta(days=30))
        self.date_to = QDateEdit()
        self.date_to.setCalendarPopup(True)
        self.date_to.setDate(date.today())
        self.expiry_days = QSpinBox()
        self.expiry_days.setRange(1, 365)
        self.expiry_days.setValue(30)
        filters_row = QHBoxLayout()
        filters_row.setSpacing(SPACE_MD)
        filters_row.addWidget(QLabel("من:"))
        filters_row.addWidget(self.date_from)
        filters_row.addWidget(QLabel("إلى:"))
        filters_row.addWidget(self.date_to)
        filters_row.addWidget(QLabel("أيام الصلاحية:"))
        filters_row.addWidget(self.expiry_days)
        filters_layout.addRow(filters_row)
        btn_row = QHBoxLayout()
        btn_row.setSpacing(SPACE_MD)
        self.refresh_btn = QPushButton("تحديث")
        self.refresh_btn.clicked.connect(self._load_report)
        self.export_btn = QPushButton("تصدير CSV")
        self.export_btn.clicked.connect(self._export_csv)
        btn_row.addWidget(self.refresh_btn)
        btn_row.addWidget(self.export_btn)
        filters_layout.addRow(btn_row)
        right.addWidget(filters_group)
        right.addWidget(self.stacked)

        layout.addLayout(right, 1)
        self.menu_list.setCurrentRow(0)
        self._on_report_changed(0)

    def _current_report(self) -> str:
        row = self.menu_list.currentRow()
        if row < 0:
            return "daily_sales"
        item = self.menu_list.item(row)
        return item.data(Qt.ItemDataRole.UserRole) or "daily_sales"

    def _on_report_changed(self, row: int) -> None:
        if row >= 0:
            self.stacked.setCurrentIndex(row)
            self._load_report()


    def _load_report(self) -> None:
        key = self._current_report()
        date_from = self.date_from.date().toPython()
        date_to = self.date_to.date().toPython()
        table = self.tables.get(key)
        if not table:
            return
        try:
            if key == "daily_sales":
                data = ReportService.daily_sales(date_from, date_to)
                self._fill_table(table, ["التاريخ", "عدد الفواتير", "إجمالي المبيعات"], data, ["date", "invoice_count", "total_sales"])
            elif key == "profit":
                data = ReportService.profit_report(date_from, date_to)
                self._fill_table(table, ["التاريخ", "الإيرادات", "المرتجعات", "التكلفة", "الربح"], data, ["date", "revenue", "returns", "cost", "profit"])
            elif key == "best_selling":
                data = ReportService.best_selling_products(date_from, date_to)
                self._fill_table(table, ["المنتج", "الكمية المباعة", "إجمالي الإيرادات"], data, ["product_name", "quantity_sold", "total_revenue"])
            elif key == "stock_movement":
                data = ReportService.stock_movement(date_from, date_to)
                self._fill_table(table, ["التاريخ", "المنتج", "الكمية", "النوع", "المرجع"], data, ["date", "product_name", "quantity", "movement_type", "reference_type"])
            elif key == "debts":
                data = ReportService.debts_report()
                self._fill_table(table, ["العميل", "الهاتف", "الدين"], data, ["name", "phone", "debt"])
            elif key == "purchases":
                data = ReportService.purchases_report(date_from, date_to)
                self._fill_table(table, ["رقم الفاتورة", "التاريخ", "المورد", "الإجمالي", "طريقة الدفع"], data, ["invoice_number", "date", "supplier", "total", "payment_method"])
            elif key == "cashier":
                data = ReportService.cashier_report(date_from, date_to)
                self._fill_table(table, ["الكاشير", "عدد الفواتير", "إجمالي المبيعات"], data, ["cashier_name", "invoice_count", "total_sales"])
            elif key == "near_expiry":
                data = ReportService.near_expiry_products(self.expiry_days.value())
                self._fill_table(table, ["المنتج", "تاريخ الصلاحية", "الكمية", "رقم الدفعة"], data, ["product_name", "expiry_date", "quantity", "batch_number"])
            elif key == "low_quantity":
                data = ReportService.low_quantity_products()
                self._fill_table(table, ["المنتج", "الحد الأدنى", "الكمية الحالية"], data, ["product_name", "min_stock", "current_stock"])
            elif key == "expenses":
                data = ReportService.expenses_report(date_from, date_to)
                self._fill_table(table, ["التاريخ", "المبلغ", "التصنيف", "الوصف"], data, ["date", "amount", "category", "description"])
            elif key == "shifts":
                data = ReportService.shifts_report(date_from, date_to)
                self._fill_table(table, ["الكاشير", "الفتح", "الإغلاق", "الافتتاحي", "المتوقع", "الفعلي", "الفرق", "الحالة"], data, ["cashier", "opened_at", "closed_at", "opening_balance", "expected_balance", "closing_balance", "difference", "status"])
        except ReportServiceError as e:
            QMessageBox.critical(self, "خطأ", str(e))

    def _fill_table(self, table: QTableWidget, headers: list[str], data: list[dict], keys: list[str]) -> None:
        def _fmt(val):
            if val is None:
                return ""
            if hasattr(val, "strftime"):
                return val.strftime("%Y-%m-%d %H:%M") if getattr(val, "hour", 0) or getattr(val, "minute", 0) else val.strftime("%Y-%m-%d")
            if isinstance(val, (int, float)) and not isinstance(val, bool):
                return f"{float(val):,.2f}" if isinstance(val, float) or float(val) != int(val) else str(int(val))
            return str(val)

        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setRowCount(len(data))
        for row, row_data in enumerate(data):
            for col, key in enumerate(keys):
                val = row_data.get(key)
                table.setItem(row, col, QTableWidgetItem(_fmt(val)))
        table.resizeColumnsToContents()
        if table.columnCount() > 0:
            table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)

    def _export_csv(self) -> None:
        key = self._current_report()
        table = self.tables.get(key)
        if not table or table.rowCount() == 0:
            QMessageBox.warning(self, "تنبيه", "لا توجد بيانات للتصدير.")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "حفظ CSV", "", "CSV (*.csv)"
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                headers = [table.horizontalHeaderItem(i).text() for i in range(table.columnCount())]
                writer.writerow(headers)
                for row in range(table.rowCount()):
                    writer.writerow(
                        table.item(row, col).text() if table.item(row, col) else ""
                        for col in range(table.columnCount())
                    )
            QMessageBox.information(self, "تم", f"تم التصدير إلى {path}")
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"فشل التصدير: {e}")
