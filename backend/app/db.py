"""Database connection helpers (pg8000, a pure-Python PostgreSQL driver)."""

import os
import queue
import ssl
from contextlib import contextmanager
from urllib.parse import parse_qs, unquote, urlparse

import pg8000.dbapi
from dotenv import load_dotenv

load_dotenv()


def _connect_kwargs(url: str) -> dict:
    parts = urlparse(url)
    if parts.scheme not in ("postgres", "postgresql"):
        raise ValueError("DATABASE_URL must start with postgres:// or postgresql://")
    kwargs = {
        "user": unquote(parts.username or ""),
        "password": unquote(parts.password or ""),
        "host": parts.hostname or "localhost",
        "port": parts.port or 5432,
        "database": parts.path.lstrip("/") or "postgres",
        "timeout": 30,
    }
    sslmode = parse_qs(parts.query).get("sslmode", ["prefer"])[0]
    if sslmode in ("require", "verify-ca", "verify-full"):
        kwargs["ssl_context"] = ssl.create_default_context()
    return kwargs


def connect():
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError("DATABASE_URL is not set. Copy .env.example to backend/.env and fill it in.")
    return pg8000.dbapi.connect(**_connect_kwargs(url))


@contextmanager
def transaction():
    conn = connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


class Pool:
    """A tiny connection pool for the API.

    Opening a new encrypted connection costs a few hundred milliseconds or more,
    so the API keeps up to `size` idle connections and reuses them. A connection
    that fails is thrown away instead of being returned.
    """

    def __init__(self, size: int = 5):
        self._idle: queue.LifoQueue = queue.LifoQueue(maxsize=size)

    def query(self, sql: str, params: tuple = ()) -> list[dict]:
        try:
            conn = self._idle.get_nowait()
        except queue.Empty:
            conn = connect()
        try:
            rows = fetch_all(conn, sql, params)
            conn.rollback()  # end the read transaction so the connection is clean for reuse
        except Exception:
            conn.close()
            raise
        try:
            self._idle.put_nowait(conn)
        except queue.Full:
            conn.close()
        return rows


def fetch_all(conn, sql: str, params: tuple = ()) -> list[dict]:
    cur = conn.cursor()
    cur.execute(sql, params)
    if cur.description is None:
        return []
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, row, strict=True)) for row in cur.fetchall()]
