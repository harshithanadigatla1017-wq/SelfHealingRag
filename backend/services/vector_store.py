import chromadb
import uuid
# Create/Open database
client = chromadb.PersistentClient(path="chroma_db")

collection = client.get_or_create_collection(
    name="documents"
)



def store_embeddings(chunks, embeddings, filename):

    existing = collection.count()

    ids = [
        str(existing + i)
        for i in range(len(chunks))
    ]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=[
            {
                "chunk": i,
                "filename": filename
            }
            for i in range(len(chunks))
        ]
    )
print("Total documents:", collection.count())
def search(query_embedding, n_results=3):
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )

    return results