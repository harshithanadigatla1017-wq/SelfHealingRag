"""
The most important tests: one account must never see or search another
account's documents.
"""
import pytest

from services import db, vector_store
from services.retriever import retrieve


def upload(client, headers, name, pdf_bytes):
    return client.post(
        "/upload",
        headers=headers,
        files={"file": (name, pdf_bytes, "application/pdf")},
    )


def my_files(client, headers):
    res = client.get("/documents", headers=headers)
    assert res.status_code == 200
    return {d["filename"] for d in res.json()["documents"]}


def test_upload_requires_sign_in(client, make_pdf):
    res = client.post(
        "/upload", files={"file": ("a.pdf", make_pdf("hello"), "application/pdf")}
    )
    assert res.status_code == 401


def test_each_user_sees_only_their_own_documents(client, signup, make_pdf):
    a = signup("a@example.com")
    b = signup("b@example.com")

    assert upload(client, a, "only-a.pdf", make_pdf("alpha alpha alpha")).status_code == 200
    assert upload(client, b, "only-b.pdf", make_pdf("bravo bravo bravo")).status_code == 200

    assert my_files(client, a) == {"only-a.pdf"}
    assert my_files(client, b) == {"only-b.pdf"}


def test_same_filename_for_two_users_does_not_collide(client, signup, make_pdf):
    a = signup("a@example.com")
    b = signup("b@example.com")

    upload(client, a, "notes.pdf", make_pdf("alpha content"))
    upload(client, b, "notes.pdf", make_pdf("bravo content"))

    assert my_files(client, a) == {"notes.pdf"}
    assert my_files(client, b) == {"notes.pdf"}

    # B deleting "notes.pdf" must not touch A's copy.
    client.delete("/documents/notes.pdf", headers=b)
    assert my_files(client, b) == set()
    assert my_files(client, a) == {"notes.pdf"}


def test_search_never_returns_another_users_text(client, signup, make_pdf):
    a = signup("a@example.com")
    b = signup("b@example.com")
    upload(client, a, "secret.pdf", make_pdf("TOPSECRETALPHA"))
    upload(client, b, "other.pdf", make_pdf("harmless bravo text"))

    user_ids = {
        email: client.get("/auth/me", headers=h).json()["user"]["id"]
        for email, h in (("a", a), ("b", b))
    }

    from_b = retrieve("TOPSECRETALPHA", user_id=user_ids["b"])
    assert all("TOPSECRETALPHA" not in chunk for chunk in from_b)

    # Naming A's file does not help B either.
    from_b_named = retrieve("TOPSECRETALPHA", "secret.pdf", user_ids["b"])
    assert from_b_named == []

    from_a = retrieve("TOPSECRETALPHA", user_id=user_ids["a"])
    assert any("TOPSECRETALPHA" in chunk for chunk in from_a)


def test_retrieve_without_a_user_fails_closed():
    with pytest.raises(ValueError):
        retrieve("anything")
    with pytest.raises(ValueError):
        vector_store.owner_filter(None)


@pytest.mark.skipif(
    db.USE_POSTGRES, reason="ownerless chunks only exist in the old Chroma store"
)
def test_old_chunks_without_an_owner_are_invisible(client, signup):
    a = signup("a@example.com")
    vector_store.collection.add(
        ids=["legacy"],
        documents=["legacy text"],
        embeddings=[[0.1] * 384],
        metadatas=[{"filename": "old.pdf", "chunk": 0}],
    )
    assert my_files(client, a) == set()


def test_reupload_replaces_instead_of_duplicating(client, signup, make_pdf):
    a = signup("a@example.com")
    upload(client, a, "doc.pdf", make_pdf("first version"))
    first = client.get("/documents", headers=a).json()["documents"][0]["chunks"]

    upload(client, a, "doc.pdf", make_pdf("first version"))
    docs = client.get("/documents", headers=a).json()["documents"]

    assert len(docs) == 1
    assert docs[0]["chunks"] == first


def test_delete_removes_chunks_and_file(client, signup, make_pdf):
    a = signup("a@example.com")
    user_id = client.get("/auth/me", headers=a).json()["user"]["id"]
    upload(client, a, "gone.pdf", make_pdf("delete me"))

    saved = client.upload_dir / str(user_id) / "gone.pdf"
    assert saved.exists()

    assert client.delete("/documents/gone.pdf", headers=a).status_code == 200
    assert my_files(client, a) == set()
    assert not saved.exists()


def test_path_traversal_in_filename_is_neutralised(client, signup, make_pdf):
    a = signup("a@example.com")
    res = upload(client, a, "..\\..\\evil.pdf", make_pdf("some text"))

    assert res.status_code == 200
    assert res.json()["filename"] == "evil.pdf"
    # Nothing was written outside the upload folder.
    assert not (client.upload_dir.parent / "evil.pdf").exists()


def test_bad_uploads_are_rejected(client, signup, make_pdf):
    a = signup("a@example.com")

    not_pdf = client.post(
        "/upload", headers=a, files={"file": ("a.txt", b"hello", "text/plain")}
    )
    assert not_pdf.status_code == 400

    corrupt = upload(client, a, "broken.pdf", b"this is not a pdf")
    assert corrupt.status_code == 422

    blank = upload(client, a, "blank.pdf", make_pdf(" "))
    assert blank.status_code == 422

    assert my_files(client, a) == set()