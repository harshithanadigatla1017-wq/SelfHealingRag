"""
Vector storage in Postgres (pgvector). Used when DATABASE_URL is set.

Every function takes a user_id and puts it in the WHERE clause, so one
account can never read or change another account's chunks. A missing user_id
raises an error instead of searching everyone.
"""
from services import db


def _require_user(user_id):
    if user_id is None:
        raise ValueError("user_id is required")


def _vector(values):
    return "[" + ",".join(repr(float(v)) for v in values) + "]"


def delete_document(user_id, filename):
    _require_user(user_id)
    with db.connection() as conn:
        conn.execute(
            "DELETE FROM chunks WHERE user_id = %s AND filename = %s",
            (user_id, filename),
        )


def store_embeddings(chunks, embeddings, filename, user_id):
    _require_user(user_id)
    if not chunks:
        return 0

    rows = [
        (user_id, filename, i, chunk, _vector(embedding))
        for i, (chunk, embedding) in enumerate(zip(chunks, embeddings))
    ]

    # One transaction: re-uploading replaces the old copy, and a failure
    # halfway never leaves the document half stored.
    with db.connection() as conn:
        conn.execute(
            "DELETE FROM chunks WHERE user_id = %s AND filename = %s",
            (user_id, filename),
        )
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO chunks (user_id, filename, chunk, content, embedding) "
                "VALUES (%s, %s, %s, %s, %s::vector)",
                rows,
            )

    return len(rows)


def list_documents(user_id):
    _require_user(user_id)
    with db.connection() as conn:
        rows = conn.execute(
            "SELECT filename, count(*) FROM chunks "
            "WHERE user_id = %s GROUP BY filename ORDER BY filename",
            (user_id,),
        ).fetchall()
    return [{"filename": name, "chunks": count} for name, count in rows]


def search_chunks(query_embedding, user_id, filename=None, n_results=3):
    _require_user(user_id)

    sql = "SELECT content FROM chunks WHERE user_id = %s"
    params = [user_id]
    if filename:
        sql += " AND filename = %s"
        params.append(filename)
    sql += " ORDER BY embedding <=> %s::vector LIMIT %s"
    params += [_vector(query_embedding), n_results]

    with db.connection() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [row[0] for row in rows]