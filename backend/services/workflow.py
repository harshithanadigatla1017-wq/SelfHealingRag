from typing import TypedDict

from langgraph.graph import StateGraph, END

from services.retriever import retrieve
from services.generator import generate_answer
from services.critic import evaluate
from services.query_rewriter import rewrite_query


class GraphState(TypedDict):

    question: str

    filename: str

    chunks: list

    answer: str

    verdict: str

    retries: int


# ---------------- RETRIEVE ---------------- #

def retrieve_node(state):
    chunks = retrieve(
    state["question"],
    state.get("filename")
)
    state["chunks"] = chunks
    return state


# ---------------- GENERATE ---------------- #

def generate_node(state):
    answer = generate_answer(
        state["question"],
        state["chunks"]
    )

    state["answer"] = answer

    return state


# ---------------- CRITIC ---------------- #

def critic_node(state):

    result = evaluate(
        state["question"],
        state["answer"],
        state["chunks"]
    )

    state["verdict"] = result["verdict"]
    state["confidence"] = result["confidence"]

    return state


# ---------------- QUERY REWRITE ---------------- #

def rewrite_node(state):

    rewritten = rewrite_query(state["question"])

    state["question"] = rewritten

    state["retries"] += 1

    return state


# ---------------- DECISION ---------------- #

def should_retry(state):

    if state["verdict"] == "YES":
        return END

    if state["retries"] >= 2:
        return END

    return "rewrite"


# ---------------- GRAPH ---------------- #

workflow = StateGraph(GraphState)

workflow.add_node("retrieve", retrieve_node)
workflow.add_node("generate", generate_node)
workflow.add_node("critic", critic_node)
workflow.add_node("rewrite", rewrite_node)

workflow.set_entry_point("retrieve")

workflow.add_edge("retrieve", "generate")
workflow.add_edge("generate", "critic")

workflow.add_conditional_edges(
    "critic",
    should_retry
)

workflow.add_edge("rewrite", "retrieve")

graph = workflow.compile()