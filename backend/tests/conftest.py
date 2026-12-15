"""
Shared test setup.

Tests never call Gemini and never download the embedding model:
  * services.embeddings is replaced by a tiny fake (below)
  * the language-model functions are patched inside each test that needs them
Each test gets its own empty user database, vector database and upload folder
in a temporary directory, so tests cannot affect each other or your real data.
"""
import hashlib
import os
import sys
import types

# These must be set BEFORE the app is imported.
# Tests use local SQLite + Chroma in a temp folder by default. To run them
# against Postgres instead, set TEST_DATABASE_URL to an EMPTY test database
# (the tests wipe its tables). A DATABASE_URL from your shell is ignored on
# purpose, so tests can never touch a real database.
if os.getenv("TEST_DATABASE_URL"):
    os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]
else:
    os.environ.pop("DATABASE_URL", None)

os.environ.setdefault("GEMINI_API_KEY", "test-key")
os.environ.setdefault("JWT_SECRET", "test-secret-not-for-production-0123456789abcdef")


class _FakeVector(list):
    def tolist(self):
        return list(self)


class _FakeModel:
    def encode(self, text):
        # 384 numbers, the same size as the real all-MiniLM-L6-v2 vectors.
        digest = hashlib.sha256(text.encode("utf-8")).digest() * 12
        return _FakeVector([b / 255 for b in digest])


_fake_embeddings = types.ModuleType("services.embeddings")
_fake_embeddings.model = _FakeModel()
_fake_embeddings.generate_embeddings = (
    lambda chunks: [_fake_embeddings.model.encode(c).tolist() for c in chunks]
)
sys.modules["services.embeddings"] = _fake_embeddings

import fitz  # noqa: E402  (PyMuPDF)
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from routers import auth as auth_router  # noqa: E402
from routers import upload as upload_router  # noqa: E402
from services import db, users, vector_store  # noqa: E402


@pytest.fixture
def client(tmp_path, monkeypatch):
    if db.USE_POSTGRES:
        # Empty tables for every test (chunks go with users via the cascade).
        with db.connection() as conn:
            conn.execute("TRUNCATE users RESTART IDENTITY CASCADE")
    else:
        import chromadb

        # Fresh user database
        monkeypatch.setattr(users, "DB_PATH", tmp_path / "users.db")
        users.init_db()

        # Fresh vector database
        chroma = chromadb.PersistentClient(path=str(tmp_path / "chroma"))
        collection = chroma.get_or_create_collection("documents")
        monkeypatch.setattr(vector_store, "collection", collection)

    # Fresh upload folder
    uploads = tmp_path / "uploads"
    uploads.mkdir()
    monkeypatch.setattr(upload_router, "UPLOAD_FOLDER", str(uploads))

    # Reset the in-memory sign-in lockout
    auth_router._failures.clear()

    from app import app

    test_client = TestClient(app)
    test_client.upload_dir = uploads
    return test_client


@pytest.fixture
def make_pdf():
    """make_pdf("some text") -> bytes of a real one-page PDF."""

    def _make(text):
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((72, 72), text)
        data = doc.tobytes()
        doc.close()
        return data

    return _make


@pytest.fixture
def signup(client):
    """signup("a@example.com") -> headers with that user's token."""

    def _signup(email, password="password123"):
        res = client.post(
            "/auth/signup", json={"email": email, "password": password}
        )
        assert res.status_code == 201, res.text
        return {"Authorization": f"Bearer {res.json()['token']}"}

    return _signup