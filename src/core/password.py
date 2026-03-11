"""
تجزئة وتحقق كلمات المرور
Secure password hashing using bcrypt
"""
import bcrypt


def hash_password(password: str) -> str:
    """تجزئة كلمة المرور بشكل آمن."""
    return bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt(rounds=12),
    ).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """التحقق من صحة كلمة المرور مقابل التجزئة المخزنة."""
    try:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            password_hash.encode("utf-8"),
        )
    except (ValueError, TypeError):
        return False
