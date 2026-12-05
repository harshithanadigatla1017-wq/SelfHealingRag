
"""
ONE-TIME helper (optional): give your old, ownerless documents to an account.

Documents uploaded before accounts existed have no owner, so after the
per-user update nobody can see them. Either re-upload your PDFs, or run this
from the backend folder (with your venv active):

    python migrate_assign_owner.py you@example.com

The account must already exist (sign up in the app first).
"""
import sys

from services import users
from services.vector_store import collection


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python migrate_assign_owner.py you@example.com")

    user = users.get_user_by_email(sys.argv[1].strip().lower())
    if user is None:
        sys.exit("No account with that email. Sign up in the app first.")

    data = collection.get(include=["metadatas"])

    ids, metadatas = [], []
    for item_id, meta in zip(data["ids"], data["metadatas"]):
        meta = dict(meta or {})
        if "user_id" not in meta:
            meta["user_id"] = user["id"]
            ids.append(item_id)
            metadatas.append(meta)

    if not ids:
        print("Nothing to assign: every chunk already has an owner.")
        return

    for start in range(0, len(ids), 500):
        collection.update(
            ids=ids[start:start + 500],
            metadatas=metadatas[start:start + 500],
        )

    print(f"Assigned {len(ids)} chunks to {user['email']}.")


if __name__ == "__main__":
    main()
