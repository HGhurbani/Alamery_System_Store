"""
نظام التصميم الموحد - بقالة العامري
Unified design system: colors, typography, spacing, component styles.
RTL Arabic-first. Professional Arabic business desktop inspired by modern POS/ERP.

Design principles:
- Clean surfaces, subtle borders, rounded corners, balanced whitespace
- Strong readability. No gradients or decorative effects.
- POS screen is highest-priority for usability and speed.
"""
from typing import Final

# ─── Color palette ─────────────────────────────────────────────────────────
# Neutral base
COLOR_BG: Final[str] = "#f5f5f5"
COLOR_BG_CARD: Final[str] = "#ffffff"
COLOR_BG_INPUT: Final[str] = "#ffffff"
COLOR_BORDER: Final[str] = "#e0e0e0"
COLOR_BORDER_FOCUS: Final[str] = "#4a90a4"
COLOR_TEXT: Final[str] = "#2c3e50"
COLOR_TEXT_MUTED: Final[str] = "#7f8c8d"
COLOR_TEXT_INVERSE: Final[str] = "#ffffff"

# Primary action (teal - professional, calm)
COLOR_PRIMARY: Final[str] = "#2d7d7d"
COLOR_PRIMARY_HOVER: Final[str] = "#246b6b"
COLOR_PRIMARY_ACTIVE: Final[str] = "#1d5a5a"

# Success, warning, danger
COLOR_SUCCESS: Final[str] = "#27ae60"
COLOR_WARNING: Final[str] = "#f39c12"
COLOR_DANGER: Final[str] = "#c0392b"
COLOR_INFO: Final[str] = "#3498db"

# Status badges
COLOR_BADGE_OPEN: Final[str] = "#27ae60"
COLOR_BADGE_CLOSED: Final[str] = "#95a5a6"
COLOR_BADGE_DEBT: Final[str] = "#e74c3c"
COLOR_BADGE_ALERT: Final[str] = "#f39c12"
COLOR_BADGE_EXPIRY: Final[str] = "#e67e22"

# Table
COLOR_TABLE_HEADER: Final[str] = "#ecf0f1"
COLOR_TABLE_ALT_ROW: Final[str] = "#fafafa"
COLOR_TABLE_HOVER: Final[str] = "#f0f7f7"

# ─── Spacing (px) ──────────────────────────────────────────────────────────
SPACE_XS: Final[int] = 4
SPACE_SM: Final[int] = 8
SPACE_MD: Final[int] = 12
SPACE_LG: Final[int] = 16
SPACE_XL: Final[int] = 24
SPACE_XXL: Final[int] = 32

# ─── Typography ────────────────────────────────────────────────────────────
FONT_FAMILY: Final[str] = "Segoe UI, Arial, Tahoma, sans-serif"
FONT_SIZE_XS: Final[int] = 11
FONT_SIZE_SM: Final[int] = 12
FONT_SIZE_MD: Final[int] = 13
FONT_SIZE_LG: Final[int] = 15
FONT_SIZE_XL: Final[int] = 18
FONT_SIZE_TITLE: Final[int] = 22
FONT_SIZE_HERO: Final[int] = 28

# ─── Border radius ─────────────────────────────────────────────────────────
RADIUS_SM: Final[int] = 4
RADIUS_MD: Final[int] = 6
RADIUS_LG: Final[int] = 8
RADIUS_XL: Final[int] = 12

# ─── Main application stylesheet ─────────────────────────────────────────────
def get_app_stylesheet() -> str:
    """Global stylesheet for the entire application."""
    return f"""
    /* Base */
    QWidget {{
        background-color: {COLOR_BG};
        color: {COLOR_TEXT};
        font-family: {FONT_FAMILY};
        font-size: {FONT_SIZE_MD}px;
    }}

    QMainWindow {{
        background-color: {COLOR_BG};
    }}

    /* Menu bar */
    QMenuBar {{
        background-color: {COLOR_BG_CARD};
        color: {COLOR_TEXT};
        padding: {SPACE_SM}px;
        border-bottom: 1px solid {COLOR_BORDER};
    }}
    QMenuBar::item {{
        padding: {SPACE_SM}px {SPACE_MD}px;
        border-radius: {RADIUS_SM}px;
    }}
    QMenuBar::item:selected {{
        background-color: {COLOR_TABLE_HOVER};
    }}

    /* Status bar */
    QStatusBar {{
        background-color: {COLOR_BG_CARD};
        color: {COLOR_TEXT_MUTED};
        padding: {SPACE_SM}px {SPACE_MD}px;
        border-top: 1px solid {COLOR_BORDER};
        font-size: {FONT_SIZE_SM}px;
    }}

    /* Inputs */
    QLineEdit, QTextEdit, QPlainTextEdit {{
        background-color: {COLOR_BG_INPUT};
        color: {COLOR_TEXT};
        border: 1px solid {COLOR_BORDER};
        border-radius: {RADIUS_SM}px;
        padding: {SPACE_SM}px {SPACE_MD}px;
        font-size: {FONT_SIZE_MD}px;
        min-height: 24px;
    }}
    QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {{
        border-color: {COLOR_BORDER_FOCUS};
    }}
    QLineEdit:disabled, QTextEdit:disabled, QPlainTextEdit:disabled {{
        background-color: {COLOR_TABLE_HEADER};
        color: {COLOR_TEXT_MUTED};
    }}

    QComboBox {{
        background-color: {COLOR_BG_INPUT};
        color: {COLOR_TEXT};
        border: 1px solid {COLOR_BORDER};
        border-radius: {RADIUS_SM}px;
        padding: {SPACE_SM}px {SPACE_MD}px;
        min-height: 24px;
    }}
    QComboBox:focus {{
        border-color: {COLOR_BORDER_FOCUS};
    }}
    QComboBox::drop-down {{
        border: none;
        width: 24px;
    }}

    QDateEdit, QSpinBox {{
        background-color: {COLOR_BG_INPUT};
        color: {COLOR_TEXT};
        border: 1px solid {COLOR_BORDER};
        border-radius: {RADIUS_SM}px;
        padding: {SPACE_SM}px {SPACE_MD}px;
        min-height: 24px;
    }}

    /* Buttons */
    QPushButton {{
        background-color: {COLOR_BG_CARD};
        color: {COLOR_TEXT};
        border: 1px solid {COLOR_BORDER};
        border-radius: {RADIUS_SM}px;
        padding: {SPACE_SM}px {SPACE_LG}px;
        font-size: {FONT_SIZE_MD}px;
        min-height: 32px;
    }}
    QPushButton:hover {{
        background-color: {COLOR_TABLE_HOVER};
        border-color: {COLOR_BORDER_FOCUS};
    }}
    QPushButton:pressed {{
        background-color: {COLOR_BORDER};
    }}
    QPushButton:disabled {{
        background-color: {COLOR_TABLE_HEADER};
        color: {COLOR_TEXT_MUTED};
    }}

    /* Tables */
    QTableWidget {{
        background-color: {COLOR_BG_CARD};
        alternate-background-color: {COLOR_TABLE_ALT_ROW};
        gridline-color: {COLOR_BORDER};
        border: 1px solid {COLOR_BORDER};
        border-radius: {RADIUS_MD}px;
    }}
    QTableWidget::item {{
        padding: {SPACE_SM}px {SPACE_MD}px;
    }}
    QTableWidget::item:selected {{
        background-color: {COLOR_TABLE_HOVER};
        color: {COLOR_TEXT};
    }}
    QHeaderView::section {{
        background-color: {COLOR_TABLE_HEADER};
        color: {COLOR_TEXT};
        padding: {SPACE_MD}px;
        border: none;
        border-bottom: 2px solid {COLOR_BORDER};
        font-weight: bold;
        font-size: {FONT_SIZE_SM}px;
    }}

    /* Group box */
    QGroupBox {{
        font-weight: bold;
        font-size: {FONT_SIZE_MD}px;
        border: 1px solid {COLOR_BORDER};
        border-radius: {RADIUS_MD}px;
        margin-top: {SPACE_MD}px;
        padding-top: {SPACE_LG}px;
    }}
    QGroupBox::title {{
        subcontrol-origin: margin;
        subcontrol-position: top right;
        right: {SPACE_MD}px;
        padding: 0 {SPACE_SM}px;
        background-color: {COLOR_BG_CARD};
        color: {COLOR_TEXT};
    }}

    /* List widget (sidebar) */
    QListWidget {{
        background-color: {COLOR_BG_CARD};
        border: 1px solid {COLOR_BORDER};
        border-radius: {RADIUS_MD}px;
        padding: {SPACE_SM}px;
    }}
    QListWidget::item {{
        padding: {SPACE_MD}px;
        border-radius: {RADIUS_SM}px;
    }}
    QListWidget::item:selected {{
        background-color: {COLOR_PRIMARY};
        color: {COLOR_TEXT_INVERSE};
    }}
    QListWidget::item:hover {{
        background-color: {COLOR_TABLE_HOVER};
    }}

    /* Dialog */
    QDialog {{
        background-color: {COLOR_BG_CARD};
    }}

    QDialogButtonBox QPushButton {{
        min-width: 80px;
    }}

    /* Checkbox */
    QCheckBox {{
        spacing: {SPACE_SM}px;
    }}

    /* Splitter */
    QSplitter::handle {{
        background-color: {COLOR_BORDER};
        width: 2px;
    }}

    /* Scroll bar */
    QScrollBar:vertical {{
        background: {COLOR_BG};
        width: 12px;
        border-radius: 6px;
        margin: 0;
    }}
    QScrollBar::handle:vertical {{
        background: {COLOR_BORDER};
        border-radius: 6px;
        min-height: 30px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: {COLOR_TEXT_MUTED};
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0;
    }}
"""


def get_login_stylesheet() -> str:
    """Extra styles for login window - centered, branded."""
    return f"""
    QDialog {{
        background-color: {COLOR_BG_CARD};
        border-radius: {RADIUS_LG}px;
    }}
"""


def get_dashboard_card_style() -> str:
    """Style for dashboard module cards."""
    return f"""
        background-color: {COLOR_BG_CARD};
        border: 1px solid {COLOR_BORDER};
        border-radius: {RADIUS_LG}px;
        padding: {SPACE_LG}px;
        font-size: {FONT_SIZE_MD}px;
        font-weight: bold;
        min-width: 140px;
        min-height: 90px;
    """


def get_dashboard_card_hover_style() -> str:
    return f"""
        background-color: {COLOR_TABLE_HOVER};
        border-color: {COLOR_BORDER_FOCUS};
    """


def get_pos_total_style() -> str:
    """Style for POS total label - prominent."""
    return f"""
        font-size: {FONT_SIZE_XL}px;
        font-weight: bold;
        color: {COLOR_PRIMARY};
        padding: {SPACE_MD}px;
    """


def get_pos_pay_button_style() -> str:
    """Style for primary pay button in POS."""
    return f"""
        background-color: {COLOR_SUCCESS};
        color: white;
        font-size: {FONT_SIZE_LG}px;
        font-weight: bold;
        padding: {SPACE_LG}px {SPACE_XL}px;
        min-height: 48px;
        border: none;
        border-radius: {RADIUS_MD}px;
    """


def get_pos_barcode_input_style() -> str:
    """Large barcode input for POS."""
    return f"""
        font-size: {FONT_SIZE_LG}px;
        padding: {SPACE_MD}px {SPACE_LG}px;
        min-height: 40px;
    """


def get_error_label_style() -> str:
    """Style for error messages."""
    return f"""
        color: {COLOR_DANGER};
        font-size: {FONT_SIZE_SM}px;
        padding: {SPACE_SM}px;
    """


def get_welcome_style() -> str:
    """Style for welcome/hero text."""
    return f"""
        font-size: {FONT_SIZE_TITLE}px;
        font-weight: bold;
        color: {COLOR_TEXT};
        padding: {SPACE_XL}px;
    """


def get_section_header_style() -> str:
    """Style for section headers."""
    return f"""
        font-size: {FONT_SIZE_LG}px;
        font-weight: bold;
        color: {COLOR_TEXT};
        padding: {SPACE_MD}px 0;
    """
