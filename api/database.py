import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DB_PATH = os.environ.get("CHILLKAGA_DB", "chillkaga.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _migrate():
    """Add columns to existing SQLite DBs without dropping data."""
    with engine.connect() as conn:
        for stmt in (
            "ALTER TABLE submissions ADD COLUMN plagiarism_score FLOAT DEFAULT 0.0",
            "ALTER TABLE submissions ADD COLUMN plagiarism_json TEXT DEFAULT '{}'",
        ):
            try:
                conn.execute(text(stmt))
                conn.commit()
            except Exception:
                pass


def init_db():
    from api import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    _migrate()
