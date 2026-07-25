"""
database.py
-----------
SQLAlchemy engine + session factory + declarative Base.

Everything else (models, CRUD helpers, API routes) imports from here so
there is a single source of truth for the DB connection.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config import settings

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    FastAPI dependency that yields a DB session and guarantees it is
    closed after the request finishes, even if an exception is raised.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Create all tables. Called once on app startup (dev convenience;
    in production you'd use Alembic migrations instead)."""
    from app.models import chat, research  # noqa: F401 (register models)
    Base.metadata.create_all(bind=engine)
