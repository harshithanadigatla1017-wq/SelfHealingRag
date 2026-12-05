import os
import shutil
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from services.chunker import chunk_text
from services.embeddings import generate_embeddings
from services.pdf_loader import extract_text
from services.security import get_current_user
from services.vector_store import (
    delete_document,
    list_documents,
    store_embeddings,
)

router = APIRouter()

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def _user_folder(user_id):
    # Each user gets their own folder, so same-named files never overwrite
    # each other.
    folder = os.path.join(UPLOAD_FOLDER, str(user_id))
    os.makedirs(folder, exist_ok=True)
    return folder


def _safe_name(name):
    # Keep only the file name: "..\\..\\evil.pdf" becomes "evil.pdf".
    return Path((name or "").replace("\\", "/")).name


def _remove(path):
    # Best effort: a file that cannot be deleted right now must not turn a
    # clean 422 message into a 500 crash.
    try:
        os.remove(path)
    except OSError:
        pass


# A plain `def` (not `async def`): FastAPI runs it in a worker thread, so a
# slow upload no longer freezes the whole server, including sign-in.
@router.post("/upload")
def upload_pdf(
    file: UploadFile = File(...),
    user: dict = Depends(get_current_user),
):
    filename = _safe_name(file.filename)

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    # Save uploaded PDF
    file_path = os.path.join(_user_folder(user["id"]), filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Extract text
    text = None
    try:
        text = extract_text(file_path)
    except Exception:
        pass

    # Clean up OUTSIDE the except block: on Windows the failed PDF reader
    # still holds the file open until the except block has finished.
    if text is None:
        _remove(file_path)
        raise HTTPException(status_code=422, detail="Could not read this PDF.")

    # Split into chunks
    chunks = chunk_text(text)

    if not chunks:
        _remove(file_path)
        raise HTTPException(
            status_code=422,
            detail="No readable text found in this PDF. Scanned PDFs are not supported yet.",
        )

    # Generate embeddings
    embeddings = generate_embeddings(chunks)

    # Store in ChromaDB, tagged with the owner
    store_embeddings(chunks, embeddings, filename, user["id"])

    # Return response
    return {
        "filename": filename,
        "characters": len(text),
        "chunks": len(chunks),
        "stored": True
    }


@router.get("/documents")
def my_documents(user: dict = Depends(get_current_user)):
    """The signed-in user's PDFs (never anyone else's)."""
    return {"documents": list_documents(user["id"])}


@router.delete("/documents/{filename}")
def delete_my_document(filename: str, user: dict = Depends(get_current_user)):
    name = _safe_name(filename)

    delete_document(user["id"], name)

    path = os.path.join(_user_folder(user["id"]), name)
    if os.path.exists(path):
        os.remove(path)

    return {"deleted": name}