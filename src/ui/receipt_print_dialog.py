"""
نافذة معاينة وطباعة الإيصال
Receipt print preview dialog - Arabic RTL
"""
from PySide6.QtCore import Qt, QSizeF
from PySide6.QtGui import QPageLayout, QPageSize, QTextDocument
from PySide6.QtPrintSupport import QPrintPreviewDialog, QPrinter
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from src.services.print_service import build_receipt_html


class ReceiptPrintDialog(QDialog):
    """معاينة وطباعة إيصال حراري."""

    def __init__(self, receipt_data: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.receipt_data = receipt_data
        self.setWindowTitle("معاينة الإيصال")
        self.setMinimumSize(350, 500)
        self.setup_ui()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)

        html = build_receipt_html(self.receipt_data)
        self.preview = QTextBrowser()
        self.preview.setHtml(html)
        self.preview.setMinimumWidth(300)
        self.preview.setMaximumWidth(320)
        layout.addWidget(self.preview, alignment=Qt.AlignmentFlag.AlignCenter)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Print
            | QDialogButtonBox.StandardButton.Close
        )
        buttons.button(QDialogButtonBox.StandardButton.Print).clicked.connect(
            self._on_print
        )
        buttons.button(QDialogButtonBox.StandardButton.Close).clicked.connect(
            self.reject
        )
        layout.addWidget(buttons)

    def _on_print(self) -> None:
        html = build_receipt_html(self.receipt_data)
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        # 80mm عرض للطابعات الحرارية
        page_size = QPageSize(QSizeF(80, 297), QPageSize.Unit.Millimeter)
        printer.setPageSize(page_size)
        printer.setPageMargins(2, 2, 2, 2, QPageLayout.Unit.Millimeter)

        preview_dlg = QPrintPreviewDialog(printer, self)
        preview_dlg.setWindowTitle("معاينة طباعة الإيصال")
        preview_dlg.paintRequested.connect(
            lambda p: self._render_receipt(p, html)
        )
        preview_dlg.exec()

    def _render_receipt(self, printer: QPrinter, html: str) -> None:
        doc = QTextDocument()
        doc.setHtml(html)
        doc.setPageSize(printer.pageRect(QPrinter.Unit.Pixel).size())
        doc.print(printer)
