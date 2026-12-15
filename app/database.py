"""
Database connection and session management
Supports both MySQL and PostgreSQL
"""

import logging
from typing import Optional

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from app.config import settings

logger = logging.getLogger(__name__)

Base = declarative_base()

engine: Optional[Engine] = None
SessionLocal: Optional[sessionmaker] = None
DATABASE_URL: str = ""
IS_MYSQL = False
IS_POSTGRESQL = False
_db_init_error: Optional[str] = None


def _normalize_database_url(url: str) -> str:
    u = (url or "").strip()
    if u.startswith("postgres://"):
        u = u.replace("postgres://", "postgresql://", 1)
    # SQLAlchemy 2.x treats plain postgresql:// as psycopg v3 ("import psycopg").
    # Vercel/requirements use psycopg2-binary — force that driver for Neon URLs.
    if u.startswith("postgresql://"):
        u = "postgresql+psycopg2://" + u[len("postgresql://") :]
    return u


def _build_engine(url: str) -> Engine:
    u = _normalize_database_url(url)
    if not u:
        raise ValueError("DATABASE_URL is empty")
    common = dict(pool_pre_ping=True, pool_recycle=3600, echo=settings.DEBUG)
    if u.startswith("postgresql"):
        return create_engine(
            u,
            pool_size=5,
            max_overflow=10,
            **common,
        )
    if u.startswith("mysql://") or u.startswith("mysql+pymysql://"):
        return create_engine(
            u,
            pool_size=5,
            max_overflow=10,
            **common,
        )
    return create_engine(u, **common)


def _initialize_database() -> None:
    global engine, SessionLocal, DATABASE_URL, IS_MYSQL, IS_POSTGRESQL, _db_init_error
    raw = settings.DATABASE_URL or ""
    DATABASE_URL = _normalize_database_url(raw)
    IS_MYSQL = bool(
        DATABASE_URL
        and (
            DATABASE_URL.startswith("mysql://")
            or DATABASE_URL.startswith("mysql+pymysql://")
        )
    )
    IS_POSTGRESQL = bool(
        DATABASE_URL and DATABASE_URL.startswith("postgresql")
    )
    try:
        engine = _build_engine(raw)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        _db_init_error = None
        logger.info("Database engine initialized")
    except Exception as exc:
        engine = None
        SessionLocal = None
        _db_init_error = str(exc)
        logger.critical("Database engine not available: %s", exc)


_initialize_database()


def database_status() -> dict:
    if engine is not None and SessionLocal is not None:
        return {"configured": True, "error": None}
    return {"configured": False, "error": _db_init_error or "DATABASE_URL not set"}


def get_db():
    if SessionLocal is None:
        from fastapi import HTTPException, status

        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "message": "Database is not configured on the server.",
                "hint": "Set DATABASE_URL (or Vercel Neon POSTGRES_URL) in environment variables.",
                "error": _db_init_error,
            },
        )
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()