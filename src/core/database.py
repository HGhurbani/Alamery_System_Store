"""
إعداد الاتصال بقاعدة البيانات
Database connection and session management
"""
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from config.settings import DATABASE_URL, ensure_data_dir
from src.core.base import Base


def get_engine():
    """Create and return SQLAlchemy engine."""
    ensure_data_dir()
    return create_engine(
        DATABASE_URL,
        connect_args={"check_same_thread": False},
        echo=False,
    )


engine = get_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db() -> None:
    """Create all tables in the database."""
    # Import models to register them with Base.metadata
    import src.models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    _run_migrations()


def _run_migrations() -> None:
    """تشغيل ترقيات قاعدة البيانات."""
    from sqlalchemy import text
    with engine.connect() as conn:
        # إضافة عمود is_expiry_tracked إذا لم يكن موجوداً
        try:
            conn.execute(text(
                "ALTER TABLE products ADD COLUMN is_expiry_tracked BOOLEAN DEFAULT 0"
            ))
            conn.commit()
        except Exception:
            conn.rollback()

        # مرتجعات المبيعات: return_type, customer_id (للجداول القديمة فقط)
        try:
            result = conn.execute(text(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='sales_returns'"
            ))
            if result.scalar():
                for sql in [
                    "ALTER TABLE sales_returns ADD COLUMN return_type VARCHAR(30) DEFAULT 'cash_refund'",
                    "ALTER TABLE sales_returns ADD COLUMN customer_id INTEGER REFERENCES customers(id)",
                ]:
                    try:
                        conn.execute(text(sql))
                        conn.commit()
                    except Exception:
                        conn.rollback()
        except Exception:
            conn.rollback()

        # المصروفات: ربط بالوردية
        try:
            r = conn.execute(text(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='expenses'"
            ))
            if r.scalar():
                conn.execute(text(
                    "ALTER TABLE expenses ADD COLUMN shift_id INTEGER REFERENCES cashier_shifts(id)"
                ))
                conn.commit()
        except Exception:
            conn.rollback()

        # إعدادات: إضافة store_address إذا لم يكن موجوداً
        try:
            r = conn.execute(text(
                "SELECT 1 FROM application_settings WHERE key = 'store_address'"
            ))
            if not r.scalar():
                conn.execute(text(
                    "INSERT INTO application_settings (key, value, description) VALUES ('store_address', '', 'عنوان المتجر')"
                ))
                conn.commit()
        except Exception:
            conn.rollback()


@contextmanager
def get_session() -> Generator[Session, None, None]:
    """Context manager for database sessions."""
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
