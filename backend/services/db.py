"""
Optional Postgres connection (used when DATABASE_URL is set).

Without DATABASE_URL the app keeps using local SQLite + ChromaDB files, which
is what you want on your own computer. With it (for example on Render), users
and document chunks live in a hosted Postgres database with the pgvector
extension, so they survive server restarts.
"""
import atexit
import os

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
USE_POSTGRES = bool(DATABASE_URL)

EMBEDDING_DIM = 384  # all-MiniLM-L6-v2

_pool = None


def get_pool():
    global _pool
    if _pool is None:
        from psycopg_pool import ConnectionPool

        # check_connection drops connections that a serverless database
        # closed while it was idle.
        _pool = ConnectionPool(
            DATABASE_URL,
            min_size=1,
            max_size=5,
            timeout=30,
            check=ConnectionPool.check_connection,
            open=False,
        )
        _pool.open(wait=True, timeout=30)
    return _pool


def _close_pool():
    if _pool is not None:
        _pool.close()


atexit.register(_close_pool)


def connection():
    """`with db.connection() as conn:` commits on success, rolls back on error."""
    return get_pool().connection()


def init_schema():
    """Create the extension and tables if they do not exist yet."""
    with connection() as conn:
        try:
            conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
        except Exception as error:
            raise RuntimeError(
                "Could not enable the pgvector extension. Use a Postgres "
                "provider that supports pgvector (Neon, Supabase, ...)."
            ) from error

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id            SERIAL PRIMARY KEY,
                email         TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )
        conn.execute(
            f"""
            CREATE TABLE IF NOT EXISTS chunks (
                id        BIGSERIAL PRIMARY KEY,
                user_id   INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                filename  TEXT NOT NULL,
                chunk     INTEGER NOT NULL,
                content   TEXT NOT NULL,
                embedding vector({EMBEDDING_DIM}) NOT NULL
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS chunks_owner_idx "
            "ON chunks (user_id, filename)"
        )