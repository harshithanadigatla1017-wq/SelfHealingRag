"""Tiny user store.

Two backends, chosen automatically:
  * DATABASE_URL set  -> Postgres (accounts survive server restarts)
  * DATABASE_URL not set -> SQLite file next to app.py (users.db, or in
    DATA_DIR). Add users.db to .gitignore: it contains password hashes.
"""
import os
import sqlite3
from contextlib import closing
from pathlib import Path

from services import db

# DATA_DIR lets Docker keep the database on a persistent volume.
# Without it, the file stays next to app.py exactly as before.
_DATA_DIR = Path(os.getenv("DATA_DIR") or Path(__file__).resolve().parent.parent)
_DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = _DATA_DIR / "users.db"


# ---------- SQLite (local default) ----------

def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    if db.USE_POSTGRES:
        db.init_schema()
        return

    with closing(_connect()) as conn:
        with conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id            INTEGER PRIMARY KEY AUTOINCREMENT,
                    email         TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    created_at    TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )


def _sqlite_create_user(email, password_hash):
    with closing(_connect()) as conn:
        try:
            with conn:
                cur = conn.execute(
                    "INSERT INTO users (email, password_hash) VALUES (?, ?)",
                    (email, password_hash),
                )
            return cur.lastrowid
        except sqlite3.IntegrityError:
            return None


def _sqlite_get_user(column, value):
    # `column` is one of two fixed names, never user input.
    assert column in ("email", "id")
    with closing(_connect()) as conn:
        row = conn.execute(
            f"SELECT * FROM users WHERE {column} = ?", (value,)
        ).fetchone()
    return dict(row) if row else None


# ---------- Postgres ----------

def _pg_create_user(email, password_hash):
    import psycopg

    try:
        with db.connection() as conn:
            row = conn.execute(
                "INSERT INTO users (email, password_hash) VALUES (%s, %s) "
                "RETURNING id",
                (email, password_hash),
            ).fetchone()
        return row[0]
    except psycopg.errors.UniqueViolation:
        return None


def _pg_get_user(column, value):
    # `column` is one of two fixed names, never user input.
    assert column in ("email", "id")
    with db.connection() as conn:
        row = conn.execute(
            "SELECT id, email, password_hash, created_at FROM users "
            f"WHERE {column} = %s",
            (value,),
        ).fetchone()
    if row is None:
        return None
    return {
        "id": row[0],
        "email": row[1],
        "password_hash": row[2],
        "created_at": str(row[3]),
    }


# ---------- Public API (same for both backends) ----------

def create_user(email, password_hash):
    """Returns the new user id, or None if the email is already registered."""
    if db.USE_POSTGRES:
        return _pg_create_user(email, password_hash)
    return _sqlite_create_user(email, password_hash)


def get_user_by_email(email):
    if db.USE_POSTGRES:
        return _pg_get_user("email", email)
    return _sqlite_get_user("email", email)


def get_user_by_id(user_id):
    if db.USE_POSTGRES:
        return _pg_get_user("id", user_id)
    return _sqlite_get_user("id", user_id)


init_db()