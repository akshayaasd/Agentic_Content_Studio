"""
db/database.py
──────────────
Async SQLAlchemy setup for SQLite via aiosqlite.

Exports:
  engine       – AsyncEngine instance
  AsyncSessionLocal – async session factory
  Base         – declarative base for all models
  get_db()     – FastAPI dependency that yields a scoped AsyncSession
  init_db()    – coroutine that creates all tables on startup
"""
import logging

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, create_async_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from ..config import settings

logger = logging.getLogger(__name__)

# ── Engine ─────────────────────────────────────────────────────────────────────
# echo=False keeps production logs clean; flip to True for SQL debug output.
engine: AsyncEngine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    future=True,
    # SQLite-specific: allow shared cache between connections in the same process.
    connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
)

# ── Session factory ────────────────────────────────────────────────────────────
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,  # attributes remain accessible after commit
    autoflush=False,
    autocommit=False,
)


# ── Declarative base ───────────────────────────────────────────────────────────
class Base(DeclarativeBase):
    """Base class inherited by all ORM models."""
    pass


# ── FastAPI dependency ─────────────────────────────────────────────────────────
async def get_db():
    """
    Yield an AsyncSession, ensuring it is closed after the request completes.

    Usage:
        db: AsyncSession = Depends(get_db)
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# ── Table initialisation ───────────────────────────────────────────────────────
async def init_db() -> None:
    """
    Create all tables defined on Base.metadata (if they do not already exist).
    Called once during application startup via the lifespan context manager.
    """
    logger.info("Initialising database tables…")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database ready.")
