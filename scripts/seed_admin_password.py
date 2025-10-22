# scripts/seed_admin_password.py
import os, sys
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from passlib.context import CryptContext

# Load .env from .venv first, override OS env
if not load_dotenv(dotenv_path=os.path.join(os.getcwd(), ".venv", ".env"), override=True):
    print("⚠️  .venv/.env not found; falling back to OS env", file=sys.stderr)

MYSQL_HOST = os.getenv("MYSQL_HOST", "127.0.0.1").strip()
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = os.getenv("MYSQL_USER", "root").strip()
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "").strip()
MYSQL_DB = os.getenv("MYSQL_DB", "capstone").strip()

# Build URL safely (handles '@', ':', etc. in password)
url = URL.create(
    "mysql+pymysql",
    username=MYSQL_USER,
    password=MYSQL_PASSWORD,
    host=MYSQL_HOST,
    port=MYSQL_PORT,
    database=MYSQL_DB,
    query={"charset": "utf8mb4"},
)

pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
hashed = pwd.hash("admin123")

engine = create_engine(url, future=True)
with engine.begin() as conn:
    conn.execute(text("UPDATE users SET password_hash=:h WHERE username='admin'"), {"h": hashed})
print("✅ Seeded admin password to 'admin123'")
