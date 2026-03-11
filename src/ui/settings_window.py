"""
نافذة إعدادات النظام
System settings window - Arabic RTL (owner only), clean form layout
"""
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QLineEdit,
    QMessageBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from src.services.settings_service import SettingKey, SettingsService
from src.ui.theme import SPACE_LG, SPACE_XL


class SettingsWindow(QDialog):
    """نافذة إعدادات النظام."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("إعدادات النظام - بقالة العامري")
        self.setMinimumWidth(450)
        self.setup_ui()
        self._load_settings()

    def setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setSpacing(SPACE_LG)
        layout.setContentsMargins(SPACE_XL, SPACE_XL, SPACE_XL, SPACE_XL)

        form = QFormLayout()
        form.setSpacing(SPACE_LG)
        self.store_name_input = QLineEdit()
        self.store_name_input.setPlaceholderText("اسم المتجر")
        form.addRow("اسم المتجر:", self.store_name_input)

        self.store_address_input = QTextEdit()
        self.store_address_input.setPlaceholderText("عنوان المتجر")
        self.store_address_input.setMaximumHeight(60)
        form.addRow("عنوان المتجر:", self.store_address_input)

        self.receipt_footer_input = QLineEdit()
        self.receipt_footer_input.setPlaceholderText("نص تذييل الإيصال")
        form.addRow("تذييل الإيصال:", self.receipt_footer_input)

        self.currency_input = QLineEdit()
        self.currency_input.setPlaceholderText("ريال")
        form.addRow("العملة:", self.currency_input)

        layout.addLayout(form)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._on_save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def _load_settings(self) -> None:
        """تحميل الإعدادات الحالية."""
        s = SettingsService.get_all()
        self.store_name_input.setText(s.get(SettingKey.STORE_NAME, ""))
        self.store_address_input.setPlainText(s.get(SettingKey.STORE_ADDRESS, ""))
        self.receipt_footer_input.setText(s.get(SettingKey.RECEIPT_FOOTER, ""))
        self.currency_input.setText(s.get(SettingKey.CURRENCY, ""))

    def _on_save(self) -> None:
        """حفظ الإعدادات."""
        store_name = self.store_name_input.text().strip()
        if not store_name:
            QMessageBox.warning(self, "تنبيه", "يرجى إدخال اسم المتجر.")
            return
        SettingsService.set_many({
            SettingKey.STORE_NAME: store_name,
            SettingKey.STORE_ADDRESS: self.store_address_input.toPlainText().strip(),
            SettingKey.RECEIPT_FOOTER: self.receipt_footer_input.text().strip() or "شكراً لزيارتكم",
            SettingKey.CURRENCY: self.currency_input.text().strip() or "ريال",
        })
        QMessageBox.information(self, "تم", "تم حفظ الإعدادات بنجاح.")
        self.accept()
