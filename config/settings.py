"""
إعدادات التطبيق - بقالة العامري
Application configuration for Alamery Grocery Store
"""
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "alamery_pos.db"
BACKUP_DIR = DATA_DIR / "backups"

# App info
APP_NAME = "بقالة العامري"
APP_VERSION = "0.1.0"
STORE_ADDRESS = ""  # عنوان المتجر - يمكن تعديله من الإعدادات

# Database
DATABASE_URL = f"sqlite:///{DB_PATH}"

# UI
RTL_LAYOUT = True
ARABIC_LOCALE = "ar"


def ensure_data_dir() -> None:
    """Create data directory if it does not exist."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def ensure_backup_dir() -> None:
    """Create backup directory if it does not exist."""
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
