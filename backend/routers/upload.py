from fastapi import APIRouter, UploadFile, File
import os
import shutil

from services.pdf_loader import extract_text
from services.chunker import chunk_text
from services.embeddings import generate_embeddings
from services.vector_store import store_embeddings

router = APIRouter()

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    # Save uploaded PDF
    file_path = os.path.join(UPLOAD_FOLDER, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Extract text
    text = extract_text(file_path)

    # Split into chunks
    chunks = chunk_text(text)

    # Generate embeddings
    embeddings = generate_embeddings(chunks)

    # Store in ChromaDB
    store_embeddings(
    chunks,
    embeddings,
    file.filename
)

    # Return response
    return {
        "filename": file.filename,
        "characters": len(text),
        "chunks": len(chunks),
        "stored": True
    }