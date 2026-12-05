import uuid

import chromadb

# Create/Open database
client = chromadb.PersistentClient(path="chroma_db")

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
    collection.delete(where=owner_filter(user_id, filename))


def store_embeddings(chunks, embeddings, filename, user_id):
    """
    Store one PDF's chunks for one user.
    Uploading a PDF with the same name again replaces the old copy.
    """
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


def search(query_embedding, user_id, n_results=3):
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        where=owner_filter(user_id)
    )

    return results


print("Total documents:", collection.count())