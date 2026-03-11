"""
خدمة النسخ الاحتياطي
Backup service - database backup, restore, and logging
"""
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

from config.settings import BACKUP_DIR, DB_PATH, ensure_backup_dir
from src.core.database import get_session
from src.core.session_state import SessionState
from src.models.backup import BackupLog


class BackupServiceError(Exception):
    """خطأ في خدمة النسخ الاحتياطي."""
    pass


def _backup_file_path() -> Path:
    """توليد مسار ملف النسخة الاحتياطية بالوقت."""
    ensure_backup_dir()
    ts = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    return BACKUP_DIR / f"alamery_pos_{ts}.db"


def _do_copy_backup(src: Path, dst: Path) -> None:
    """نسخ ملف قاعدة البيانات باستخدام sqlite3 backup API."""
    src_conn = sqlite3.connect(str(src))
    dst_conn = sqlite3.connect(str(dst))
    try:
        src_conn.backup(dst_conn)
    finally:
        dst_conn.close()
        src_conn.close()


def create_backup(backup_type: str = "auto", notes: str | None = None) -> Path:
    """
    إنشاء نسخة احتياطية.
    backup_type: 'auto' | 'manual' | 'on_close'
    """
    if not DB_PATH.exists():
        raise BackupServiceError("ملف قاعدة البيانات غير موجود.")

    backup_path = _backup_file_path()
    try:
        _do_copy_backup(DB_PATH, backup_path)
    except Exception as e:
        raise BackupServiceError(f"فشل إنشاء النسخة الاحتياطية: {e}")

    user = SessionState.get_user()
    with get_session() as session:
        log = BackupLog(
            file_path=str(backup_path),
            backup_type=backup_type,
            created_by_id=user.id if user else None,
            notes=notes,
        )
        session.add(log)
        session.flush()

    return backup_path


def get_backup_logs(limit: int = 100) -> list[dict]:
    """جلب سجلات النسخ الاحتياطي - إرجاع قائمة من القواميس."""
    from sqlalchemy import select

    with get_session() as session:
        stmt = (
            select(BackupLog)
            .order_by(BackupLog.created_at.desc())
            .limit(limit)
        )
        rows = list(session.scalars(stmt).all())
        return [
            {
                "file_path": r.file_path,
                "backup_type": r.backup_type,
                "created_at": r.created_at,
                "notes": r.notes or "",
            }
            for r in rows
        ]


def get_available_backups() -> list[dict]:
    """جلب قائمة النسخ الاحتياطية المتاحة (من المجلد والسجل)."""
    ensure_backup_dir()
    backups = []
    for f in sorted(BACKUP_DIR.glob("alamery_pos_*.db"), reverse=True):
        if f.is_file():
            stat = f.stat()
            backups.append({
                "path": f,
                "name": f.name,
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime),
            })
    return backups[:100]


def restore_backup(backup_path: Path) -> None:
    """
    استعادة نسخة احتياطية.
    للمالك فقط - يتم التحقق في الطبقة العليا.
    """
    if not backup_path.exists():
        raise BackupServiceError("ملف النسخة الاحتياطية غير موجود.")

    if not backup_path.suffix == ".db":
        raise BackupServiceError("الملف المحدد ليس ملف قاعدة بيانات.")

    try:
        # إغلاق اتصالات SQLAlchemy قبل الاستبدال
        from src.core.database import engine
        engine.dispose()

        # نسخ النسخة الاحتياطية فوق قاعدة البيانات الحالية
        shutil.copy2(backup_path, DB_PATH)

    except Exception as e:
        raise BackupServiceError(f"فشل استعادة النسخة الاحتياطية: {e}")


def cleanup_old_backups(keep_count: int = 30) -> int:
    """حذف النسخ الاحتياطية الأقدم مع الإبقاء على آخر keep_count نسخة."""
    backups = get_available_backups()
    if len(backups) <= keep_count:
        return 0
    deleted = 0
    for b in backups[keep_count:]:
        try:
            b["path"].unlink()
            deleted += 1
        except Exception:
            pass
    return deleted
