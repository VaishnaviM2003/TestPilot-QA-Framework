"""Security helpers: password hashing and (optional) JWT generation."""
from __future__ import annotations
from typing import Final, Optional
import os, datetime as dt
from passlib.context import CryptContext
from jose import jwt, JWTError

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
JWT_SECRET: Final[str] = os.getenv("JWT_SECRET", "my_super_secret_key_1234567890")
JWT_ALG: Final[str] = os.getenv("JWT_ALG", "HS256")

def hash_password(plain: str) -> str:
    """Return bcrypt hash of a plaintext password."""
    return pwd_context.hash(plain)

def verify_password(plain: str, hashed: str) -> bool:
    """Verify plaintext vs stored hash."""
    return pwd_context.verify(plain, hashed)

def create_access_token(sub: str, minutes: int = 60) -> str:
    """Create a short-lived JWT access token."""
    payload = {"sub": sub, "exp": dt.datetime.utcnow() + dt.timedelta(minutes=minutes)}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)

def decode_token(token: str) -> Optional[str]:
    """Return subject (user id) from JWT or None if invalid/expired."""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
        return payload.get("sub")
    except JWTError:
        return None
