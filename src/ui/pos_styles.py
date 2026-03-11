"""
أنماط نقطة البيع - بقالة العامري
POS-specific styles: efficient, low-fatigue, RTL-optimized.
Used only by pos_window.py.
"""
from typing import Final

# Soft neutrals for long shifts - reduce eye strain
BG_MAIN: Final[str] = "#f0f2f5"
BG_CARD: Final[str] = "#ffffff"
BG_INPUT: Final[str] = "#ffffff"
BORDER: Final[str] = "#dde1e6"
BORDER_FOCUS: Final[str] = "#2d7d7d"
TEXT: Final[str] = "#1a1d21"
TEXT_MUTED: Final[str] = "#6b7280"

# Actions
PRIMARY: Final[str] = "#2d7d7d"
PRIMARY_HOVER: Final[str] = "#246b6b"
SUCCESS: Final[str] = "#22c55e"
SUCCESS_HOVER: Final[str] = "#16a34a"
DEBT_BTN: Final[str] = "#3b82f6"
DEBT_BTN_HOVER: Final[str] = "#2563eb"
DEBT_ALERT_BG: Final[str] = "#fef3c7"
DEBT_ALERT_BORDER: Final[str] = "#f59e0b"

# Barcode - dominant, always-ready
BARCODE_STYLE: Final[str] = f"""
    QLineEdit {{
        font-size: 18px;
        padding: 16px 20px;
        min-height: 56px;
        background-color: {BG_INPUT};
        border: 2px solid {BORDER};
        border-radius: 8px;
        color: {TEXT};
    }}
    QLineEdit:focus {{
        border-color: {BORDER_FOCUS};
    }}
"""

# Pay buttons - prominent, one-click
PAY_CASH_STYLE: Final[str] = f"""
    QPushButton {{
        background-color: {SUCCESS};
        color: white;
        font-size: 17px;
        font-weight: bold;
        min-height: 56px;
        border: none;
        border-radius: 8px;
    }}
    QPushButton:hover {{ background-color: {SUCCESS_HOVER}; }}
    QPushButton:pressed {{ background-color: #15803d; }}
"""

PAY_DEBT_STYLE: Final[str] = f"""
    QPushButton {{
        background-color: {DEBT_BTN};
        color: white;
        font-size: 17px;
        font-weight: bold;
        min-height: 56px;
        border: none;
        border-radius: 8px;
    }}
    QPushButton:hover {{ background-color: {DEBT_BTN_HOVER}; }}
"""

# Total - highly visible
TOTAL_STYLE: Final[str] = f"""
    font-size: 26px;
    font-weight: bold;
    color: {TEXT};
    padding: 16px 20px;
"""

# Customer debt - obvious but not distracting
DEBT_BAR_STYLE: Final[str] = f"""
    background-color: {DEBT_ALERT_BG};
    border: 1px solid {DEBT_ALERT_BORDER};
    border-radius: 6px;
    padding: 10px 14px;
    font-size: 13px;
    color: #92400e;
    font-weight: bold;
"""
