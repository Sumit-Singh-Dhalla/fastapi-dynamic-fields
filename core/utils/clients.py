"""
clients — environment variables and database engine
"""
import logging
import os

from core.models.models import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker
from sqlalchemy.pool import NullPool

logger = logging.getLogger(__name__)


def get_param(key: str, default: str = "") -> str:
    """Read from environment (drop-in replacement for SSM param store in local dev)."""
    return os.getenv(key, default)


# ── Environment variables ────────────────────────────────────────────────────
DATABASE_URL = get_param("DATABASE_URL", "postgresql://fifty_fin:fifty_fin@localhost:5432/nested_fields")
ENV = get_param("ENV", "development")
APP_NAME = get_param("APP_NAME", "Nested Fields Manager")


# ── Database engine (used by seed scripts and create_all) ────────────────────
def initialize_sql():
    """Create and return a scoped SQLAlchemy session."""
    try:
        engine = create_engine(DATABASE_URL, poolclass=NullPool)
        db_session = scoped_session(
            sessionmaker(autocommit=False, autoflush=False, bind=engine)
        )
        Base.query = db_session.query_property()
        return engine, db_session
    except Exception as e:
        logger.error(f"DB connection not established: {e}")
        raise Exception(f"DB connection not established: {e}")


engine, SessionLocal = initialize_sql()
