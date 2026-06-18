"""
auth.py — password hashing and login for SkinAI.

Unlike the original Next.js version, there is no insecure plaintext
"1234 always works" fallback here — every account is checked against a
real bcrypt hash, including the seeded demo accounts.
"""

import bcrypt


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:
        return False


def login(username: str, password: str, role: str):
    """Returns a user dict on success, or None on failure.

    Imported lazily to avoid a circular import with db.py (db.py needs
    hash_password from this module to seed demo accounts).
    """
    from modules.db import get_user

    user = get_user(username, role)
    if not user:
        return None
    if not verify_password(password, user["password"]):
        return None
    return {"id": user["id"], "username": user["username"], "role": user["role"]}
