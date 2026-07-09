from fastapi import APIRouter
from pydantic import BaseModel

from services.workflow import graph

router = APIRouter()


class Question(BaseModel):
    question: str
    filename: str | None = None


@router.post("/chat")
def chat(data: Question):

    result = graph.invoke({

        "question": data.question,

        "filename": data.filename,

        "chunks": [],

        "answer": "",

        "verdict": "",

        "retries": 0

    })

    return {

        "question": data.question,

        "answer": result["answer"],

        "sources": result["chunks"],

        "filename": data.filename

    }