"""Дерекқорға қосылуды баптау (SQLAlchemy)."""
import os

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./shop.db")

# SQLite бір ағынмен жұмыс істейді, сондықтан FastAPI үшін check_same_thread=False
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """Барлық ORM-модельдердің базалық класы."""


def get_db():
    """Әр сұранысқа жеке сессия беретін тәуелділік (dependency)."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
