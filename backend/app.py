import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers.upload import router as upload_router
from routers.chat import router as chat_router
from routers import auth

# Comma-separated list in the CORS_ORIGINS variable, e.g. your live frontend URL.
# Defaults to the local Vite dev servers.
ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://localhost:5174,http://localhost:5175",
    ).split(",")
    if origin.strip()
]

app = FastAPI(
    title="Self-Healing RAG",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(upload_router)
app.include_router(chat_router)
app.include_router(auth.router)


@app.get("/")
def home():
    return {
        "message": "Welcome to Self-Healing RAG"
    }