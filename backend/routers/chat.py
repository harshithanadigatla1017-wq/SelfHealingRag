from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from services.security import get_current_user
from services.workflow import graph

router = APIRouter()


class Question(BaseModel):
    question: str
    filename: str | None = None
    # plain = no critic, critic = validate once, full = validate + retry loop.
    # Default "full" keeps the web app behaving exactly as before.
    mode: Literal["plain", "critic", "full"] = "full"


@router.post("/chat")
def chat(data: Question, user: dict = Depends(get_current_user)):
    # `user` is the signed-in account: {"id": ..., "email": ...}.
    # Requests without a valid token get 401 before reaching this code.
    result = graph.invoke({
        "question": data.question,
        "search_query": data.question,
        "filename": data.filename,
        "user_id": user["id"],
        "mode": data.mode,
        "chunks": [],
        "answer": "",
        "verdict": "NO",
        "confidence": 0,
        "critic_reason": "",
        "retries": 0,
        "attempts": 0,
        "status": "processing"
    })

    return {
        "question": data.question,
        "answer": result.get("answer", ""),
        "sources": result.get("chunks", []),
        "filename": data.filename,
        "mode": data.mode,
        "validation": result.get("verdict", "NO"),
        "confidence": result.get("confidence", 0),
        "critic_reason": result.get("critic_reason", ""),
        "retries": result.get("retries", 0),
        "attempts": result.get("attempts", 0),
        "status": result.get("status", "validation_failed")
    }