import os
import uuid

from services import db, pg_store

# With DATABASE_URL set, chunks live in Postgres (pgvector) and ChromaDB is
# never imported. Without it, they live in a local ChromaDB folder.
if db.USE_POSTGRES:
    client = None
    collection = None
else:
    import chromadb

    # DATA_DIR lets Docker keep the database on a persistent volume.
    DATA_DIR = os.getenv("DATA_DIR", ".")

    client = chromadb.PersistentClient(path=os.path.join(DATA_DIR, "chroma_db"))

    collection = client.get_or_create_collection(
        name="documents"
    )


def owner_filter(user_id, filename=None):
    """
    ChromaDB `where` filter that limits a query to one user's documents
    (and optionally to one PDF of that user).

    Refuses to build a filter without a user, so a bug elsewhere can never
    turn into "search everyone's documents".
    """
    if user_id is None:
        raise ValueError("user_id is required")

    if filename:
        return {
            "$and": [
                {"user_id": user_id},
                {"filename": filename}
            ]
        }

    return {"user_id": user_id}


def delete_document(user_id, filename):
    """Remove every stored chunk of one PDF that belongs to this user."""
    if db.USE_POSTGRES:
        return pg_store.delete_document(user_id, filename)

    collection.delete(where=owner_filter(user_id, filename))


def store_embeddings(chunks, embeddings, filename, user_id):
    """
    Store one PDF's chunks for one user.
    Uploading a PDF with the same name again replaces the old copy.
    """
    if db.USE_POSTGRES:
        return pg_store.store_embeddings(chunks, embeddings, filename, user_id)

    if not chunks:
        return 0

    delete_document(user_id, filename)

    # Random ids: unlike "count + i", they never collide after deletions.
    ids = [f"{user_id}-{uuid.uuid4().hex}" for _ in chunks]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=[
            {
                "chunk": i,
                "filename": filename,
                "user_id": user_id
            }
            for i in range(len(chunks))
        ]
    )

    return len(chunks)


def list_documents(user_id):
    """[{ "filename": ..., "chunks": ... }] for this user's PDFs."""
    if db.USE_POSTGRES:
        return pg_store.list_documents(user_id)

    data = collection.get(
        where=owner_filter(user_id),
        include=["metadatas"]
    )

    counts = {}
    for meta in data.get("metadatas") or []:
        name = meta["filename"]
        counts[name] = counts.get(name, 0) + 1

    return [
        {"filename": name, "chunks": count}
        for name, count in sorted(counts.items())
    ]


def search_chunks(query_embedding, user_id, filename=None, n_results=3):
    """Text of the closest chunks, searching only this user's documents."""
    if db.USE_POSTGRES:
        return pg_store.search_chunks(query_embedding, user_id, filename, n_results)

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        where=owner_filter(user_id, filename)
    )

    documents_by_query = results.get("documents") or [[]]
    return documents_by_query[0]


if not db.USE_POSTGRES:
    print("Total documents:", collection.count())