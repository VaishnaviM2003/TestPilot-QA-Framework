"""Database session and engine configuration (MySQL / SQLAlchemy)."""
from __future__ import annotations
from typing import Generator
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase, Session

MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "capstone")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "capstone_pw")
MYSQL_DB = os.getenv("MYSQL_DB", "capstone")

DATABASE_URL = (
    f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
    "?charset=utf8mb4"
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    isolation_level="READ COMMITTED",
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

class Base(DeclarativeBase):
    """Base class for all ORM models."""

def get_db() -> Generator[Session, None, None]:
    """Yield a database session and ensure proper close (context-managed)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
