from services.embeddings import model
from services.vector_store import collection


def retrieve(query: str, filename: str = None, n_results: int = 3):
    """
    Retrieve relevant chunks from ChromaDB.

    If filename is provided, search only that PDF.
    Otherwise search all uploaded PDFs.
    """

    query_embedding = model.encode(query).tolist()

    if filename:

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where={
                "filename": filename
            }
        )

    else:

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )

    if len(results["documents"]) == 0:
        return []

    return results["documents"][0]