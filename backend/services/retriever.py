from services.embeddings import model
from services.vector_store import collection, owner_filter


def retrieve(
    query: str,
    filename: str = None,
    user_id: int = None,
    n_results: int = 3
):
    """
    Retrieve relevant chunks from ChromaDB for ONE user.

    If filename is provided, search only that PDF (of that user).
    Otherwise search all of that user's PDFs.

    user_id is required: a missing user raises an error instead of
    silently searching everybody's documents.
    """

    if user_id is None:
        raise ValueError("retrieve() needs a user_id")

    query_embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results,
        where=owner_filter(user_id, filename)
    )

    documents_by_query = results.get("documents") or [[]]
    documents = documents_by_query[0]

    # Remove duplicate chunks while preserving retrieval order
    return list(dict.fromkeys(documents))