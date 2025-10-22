# tests/conftest.py
"""
Fixtures & wiring for tests.

Covers:
- Test Fixtures (setup/cleanup/chaining)
- Organizing test code
- Arrange–Act–Assert via per-test transaction rollback
- Using Test Doubles (monkeypatch in tests)
"""
from __future__ import annotations

# --- Make project root importable ('app', etc.) ---
import sys, os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
# --------------------------------------------------

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine import URL
from fastapi.testclient import TestClient

# Load env (same as app)
load_dotenv(dotenv_path=os.path.join(os.getcwd(), ".venv", ".env"))

# Import app objects AFTER sys.path fix and env load
from app.db import get_db
from app.main import app
from app.security import create_access_token

# Build DB URL safely (handles special chars like '@' in password)
MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "capstone")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "capstone_pw")
MYSQL_DB = os.getenv("MYSQL_DB", "capstone")

TEST_URL = URL.create(
    "mysql+pymysql",
    username=MYSQL_USER,
    password=MYSQL_PASSWORD,
    host=MYSQL_HOST,
    port=MYSQL_PORT,
    database=MYSQL_DB,
    query={"charset": "utf8mb4"},
)

_engine = create_engine(TEST_URL, future=True, pool_pre_ping=True)
_SessionLocal = sessionmaker(bind=_engine, autoflush=False, autocommit=False, future=True)

# ---- Default override that FAILS fast if tests forget to supply a db session ----
def _raise_no_db_override():
    raise RuntimeError("Use the test fixture `db_session` / `client` so DB access is transactional.")

# Install the safety net
app.dependency_overrides[get_db] = _raise_no_db_override
# -------------------------------------------------------------------------------

@pytest.fixture(scope="function")
def db_session():
    """
    Per-test transactional session.
    Cleanup: rollback so DB stays unchanged (Arrange–Act–Assert neatly isolated).
    """
    connection = _engine.connect()
    trans = connection.begin()
    session = _SessionLocal(bind=connection)
    try:
        yield session
    finally:
        session.close()
        trans.rollback()
        connection.close()

@pytest.fixture(scope="function")
def client(db_session):
    """
    Fixture chaining:
    - Provide FastAPI TestClient that uses the transactional db_session.
    """
    def _get_db_override():
        yield db_session

    # Swap in our generator override for this test
    app.dependency_overrides[get_db] = _get_db_override
    try:
        with TestClient(app) as c:
            yield c
    finally:
        # Restore the safety net after each test
        app.dependency_overrides[get_db] = _raise_no_db_override

@pytest.fixture(scope="session")
def smoke_headers_admin():
    """
    Convenience headers for authenticated calls (seeded admin id=1 by default).
    """
    token = create_access_token(sub="1")
    return {"Authorization": f"Bearer {token}"}
