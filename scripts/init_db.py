"""
تهيئة قاعدة البيانات
Initialize database: create tables and optionally seed data
"""
import argparse
import sys
from pathlib import Path

# Add project root to path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


def main() -> None:
    parser = argparse.ArgumentParser(description="تهيئة قاعدة بيانات بقالة العامري")
    parser.add_argument(
        "--seed",
        action="store_true",
        help="إدخال البيانات الأولية (مالك، كاشير، وحدات، إلخ)",
    )
    parser.add_argument(
        "--update-passwords",
        action="store_true",
        help="تحديث كلمات مرور owner و cashier (بعد الترقية)",
    )
    args = parser.parse_args()

    from src.core.database import init_db

    print("Creating tables...")
    init_db()
    print("Tables created.")

    if args.seed or args.update_passwords:
        from scripts.seed_data import main as seed_main
        seed_main(force_update_passwords=args.update_passwords)


if __name__ == "__main__":
    main()
