"""
Database base configuration.

Uses SQLAlchemy async for metadata storage (documents, tasks, entities).
Vector and graph data are stored separately via ChromaDB and NetworkX.
"""

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings


# Async engine — SQLite for local, can swap to PostgreSQL
DATABASE_URL = f"sqlite+aiosqlite:///{settings.STORAGE_PATH / 'secondbrain.db'}"

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    future=True,
)

async_session_factory = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """SQLAlchemy declarative base for all models."""
    pass


async def init_db():
    """Create all tables."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def drop_db():
    """Drop all tables (for testing)."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
