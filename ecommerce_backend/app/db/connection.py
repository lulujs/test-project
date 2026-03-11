"""Database connection management"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from typing import Generator

from app.config.database import load_database_config
from app.entities import Base

_engine = None
_SessionLocal = None


def get_engine():
    """Get or create the SQLAlchemy engine"""
    global _engine
    if _engine is None:
        config = load_database_config()
        _engine = create_engine(
            f"postgresql://{config['username']}:{config['password']}"
            f"@{config['host']}:{config['port']}/{config['database']}",
            poolclass=QueuePool,
            pool_size=config.get("pool_size", 5),
            max_overflow=config.get("pool_max_overflow", 10),
            pool_timeout=config.get("pool_timeout", 30),
            pool_recycle=config.get("pool_recycle", 1800),
            echo=config.get("echo", False),
        )
    return _engine


def get_session_factory():
    """Get or create the session factory"""
    global _SessionLocal
    if _SessionLocal is None:
        engine = get_engine()
        _SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return _SessionLocal


def create_tables():
    """Create all database tables"""
    engine = get_engine()
    # Import all entity modules to register them with Base
    from app.entities import user_entity, order_entity
    Base.metadata.create_all(bind=engine)


def get_db() -> Generator[Session, None, None]:
    """Get database session for dependency injection"""
    SessionLocal = get_session_factory()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
