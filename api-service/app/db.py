# app/db.py
import asyncio
import psycopg2
from psycopg2.pool import ThreadedConnectionPool
from typing import Any
from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from .config import settings

# configure pool size as needed
_minconn = 1
_maxconn = 10

_pool: ThreadedConnectionPool | None = None


def get_pool() -> ThreadedConnectionPool:
    global _pool
    if _pool is None:
        _pool = ThreadedConnectionPool(_minconn, _maxconn, dsn=settings.DATABASE_URL)
    return _pool


def _acquire_conn():
    pool = get_pool()
    return pool.getconn()


def _release_conn(conn):
    pool = get_pool()
    pool.putconn(conn)


async def run_db(fn, *args, **kwargs):
    """
    Run a blocking DB function in a threadpool.
    The callable receives a psycopg2 connection as first implicit param.
    """
    loop = asyncio.get_running_loop()

    def _inner():
        conn = None
        try:
            conn = _acquire_conn()
            with conn.cursor() as cur:
                result = fn(conn, cur, *args, **kwargs)
                # commit if not autocommit
                try:
                    conn.commit()
                except Exception:
                    pass
                return result
        finally:
            if conn:
                _release_conn(conn)

    return await loop.run_in_executor(None, _inner)


# Create async engine for SQLAlchemy
engine = create_async_engine(settings.DATABASE_URL, echo=False)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

@asynccontextmanager
async def get_db_session():
    """Async context manager for database sessions."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
