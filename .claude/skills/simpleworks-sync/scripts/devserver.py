"""Scopit backend on a throwaway local SQLite database, for browser testing.

Run it with a Python that has the backend's requirements installed
(`pip install -r backend/requirements.txt` into a venv). It creates every
table it can on SQLite (the Postgres-only types stood in for as the tests do),
seeds one company and one verified test user, and serves on :8001.

The database and uploads live in SCOPIT_DEV_DIR (default: <temp>/scopit-dev),
never in the repo; delete that folder to start clean.
"""
import os
import sys
import tempfile
import uuid
from pathlib import Path

HERE = Path(os.environ.get("SCOPIT_DEV_DIR") or Path(tempfile.gettempdir()) / "scopit-dev")
HERE.mkdir(parents=True, exist_ok=True)
DB = HERE / "scopit_dev.db"
os.environ.setdefault("DATABASE_URL", f"sqlite:///{DB.as_posix()}")
os.environ.setdefault("ENV", "local")
os.environ.setdefault("DEBUG", "False")
os.environ.setdefault("BETA_MODE", "True")
os.environ.setdefault("SECRET_KEY", "local-browser-test-only-" + "x" * 32)
os.environ.setdefault("CORS_ORIGINS", "http://localhost:3001")
os.environ.setdefault("STORAGE_PROVIDER", "local")
os.environ.setdefault("STORAGE_BASE_DIR", str(HERE / "uploads"))

# .claude/skills/simpleworks-sync/scripts -> the repo's backend/
BACKEND = Path(__file__).resolve().parents[4] / "backend"
os.chdir(BACKEND)
sys.path.insert(0, str(BACKEND))

import sqlalchemy as sa  # noqa: E402
from sqlalchemy.sql import sqltypes  # noqa: E402

# Postgres takes an id as text where a UUID is wanted; SQLite's UUID binding
# doesn't, so text ids are turned into UUIDs first (harness only)
_uuid_bind = sqltypes.Uuid.bind_processor


def _bind_text_ids(self, dialect):
    process = _uuid_bind(self, dialect)
    if process is None:
        return None

    def bind(value):
        if isinstance(value, str):
            try:
                value = uuid.UUID(value)
            except ValueError:
                pass
        return process(value)
    return bind


sqltypes.Uuid.bind_processor = _bind_text_ids

import tests.cabinet_db  # noqa: E402,F401  (SQLite compile rules for JSONB / UUID / ARRAY)
from app.core.database import Base, engine, SessionLocal  # noqa: E402
import main  # noqa: E402

TEST_EMAIL = "bath.tester@example.com"
TEST_PASSWORD = "Bathroom-Test-2026!"
COMPANY_ID = uuid.UUID("11111111-1111-1111-1111-111111111111")


@sa.event.listens_for(engine, "connect")
def _sqlite_pragmas(dbapi_conn, _):
    cur = dbapi_conn.cursor()
    cur.execute("PRAGMA foreign_keys=ON")
    cur.close()


def create_tables():
    skipped = []
    for table in Base.metadata.sorted_tables:
        try:
            table.create(engine, checkfirst=True)
        except Exception as exc:  # a Postgres-only default or index
            skipped.append(f"{table.name}: {str(exc).splitlines()[0][:120]}")
    for s in skipped:
        print("skipped table", s)


def seed():
    from app.core.security import get_password_hash
    from app.domains.company.models import Company
    from app.domains.user.models import User

    db = SessionLocal()
    try:
        if not db.query(Company).filter(Company.id == COMPANY_ID).first():
            db.add(Company(id=COMPANY_ID, name="Test Bath Co", city="Rockville", state="MD"))
            db.flush()
        if not db.query(User).filter(User.email == TEST_EMAIL).first():
            db.add(User(email=TEST_EMAIL, hashed_password=get_password_hash(TEST_PASSWORD),
                        full_name="Bath Tester", company_id=COMPANY_ID, role="admin",
                        is_active=True, is_verified=True))
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    import uvicorn

    create_tables()
    seed()
    uvicorn.run(main.app, host="127.0.0.1", port=int(os.environ.get("SCOPIT_DEV_PORT", "8001")), log_level="warning")
