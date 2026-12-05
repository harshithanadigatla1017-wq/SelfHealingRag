from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END

from services.retriever import retrieve
from services.generator import generate_answer, GenerationError
from services.critic import evaluate
from services.query_rewriter import rewrite_query


MAX_RETRIES = 2

# Modes (used by the evaluation script; the web app uses "full"):
#   plain  -> retrieve + generate only, no critic
#   critic -> critic validates once, no retries
#   full   -> critic + query-rewrite retry loop (self-healing)
VALID_MODES = ("plain", "critic", "full")


class GraphState(TypedDict, total=False):
    question: str
    search_query: str
    filename: Optional[str]
    user_id: Optional[int]
    mode: str
    chunks: list
    answer: str
    verdict: str
    confidence: int
    critic_reason: str
    retries: int
    attempts: int
    status: str


def retrieve_node(state: GraphState):
    query = state.get("search_query") or state["question"]

    chunks = retrieve(
        query,
        state.get("filename"),
        state.get("user_id")
    )

    state["chunks"] = chunks or []

    print(
        f"Retrieval attempt {state.get('attempts', 0) + 1}: "
        f"{len(state['chunks'])} chunks found"
    )

    return state


def generate_node(state: GraphState):
    state["attempts"] = state.get("attempts", 0) + 1

    try:
        answer = generate_answer(
            state["question"],
            state.get("chunks", [])
        )
    except GenerationError as error:
        print("Generation failed:", error)
        state["answer"] = (
            "The answer could not be generated because the language "
            "model call failed. Please try again."
        )
        state["verdict"] = "NO"
        state["confidence"] = 0
        state["critic_reason"] = "generation_error"
        state["status"] = "generation_error"
        return state

    state["answer"] = answer

    return state


def after_generate(state: GraphState):
    # A failed model call ends the run: neither the critic nor a query
    # rewrite can fix an API outage.
    if state.get("status") == "generation_error":
        return "error_finish"

    # "plain" mode skips the critic completely.
    if state.get("mode") == "plain":
        return "plain_finish"

    return "critic"


def plain_finish_node(state: GraphState):
    state["verdict"] = "N/A"
    state["confidence"] = 0
    state["critic_reason"] = "critic_disabled"
    state["status"] = "unvalidated"
    return state


def critic_node(state: GraphState):
    result = evaluate(
        state["question"],
        state.get("answer", ""),
        state.get("chunks", [])
    )

    state["verdict"] = result["verdict"]
    state["confidence"] = result["confidence"]
    state["critic_reason"] = result.get(
        "reason",
        "unsupported_answer"
    )

    if state["verdict"] == "YES":
        state["status"] = "validated"
    else:
        state["status"] = state["critic_reason"]

    print(
        f"Critic: {state['verdict']} | "
        f"Reason: {state['critic_reason']} | "
        f"Confidence: {state['confidence']}"
    )

    return state


def should_retry(state: GraphState):
    if state.get("verdict") == "YES":
        return "finish"

    # A broken critic call is an infrastructure problem. Rewriting the
    # search query cannot fix it, so stop here instead of burning retries.
    if state.get("critic_reason") == "critic_error":
        return "fallback"

    # "critic" mode: validate once, never retry.
    max_retries = 0 if state.get("mode") == "critic" else MAX_RETRIES

    if state.get("retries", 0) >= max_retries:
        return "fallback"

    return "rewrite"


def rewrite_node(state: GraphState):
    current_query = (
        state.get("search_query")
        or state["question"]
    )

    try:
        rewritten_query = rewrite_query(current_query)

        if not rewritten_query or not rewritten_query.strip():
            rewritten_query = current_query

    except Exception as error:
        print("Query rewriting error:", error)
        rewritten_query = current_query

    state["search_query"] = rewritten_query.strip()
    state["retries"] = state.get("retries", 0) + 1

    print(
        f"Retry {state['retries']}/{MAX_RETRIES}: "
        f"{state['search_query']}"
    )

    return state


def fallback_node(state: GraphState):
    reason = state.get("critic_reason", "unsupported_answer")

    if reason == "no_supporting_context":
        state["answer"] = (
            "The uploaded document does not contain enough "
            "information to answer this question reliably."
        )
        state["status"] = "no_supporting_context"
    elif reason == "critic_error":
        state["answer"] = (
            "The answer could not be verified because the verification "
            "step failed. Please try again."
        )
        state["status"] = "critic_error"
    else:
        state["answer"] = (
            "I could not generate a sufficiently supported answer "
            "after multiple attempts."
        )
        state["status"] = "validation_failed"

    # A fallback is never a validated answer.
    state["verdict"] = "NO"
    state["confidence"] = 0

    return state


def finish_node(state: GraphState):
    state["status"] = "validated"
    return state


workflow = StateGraph(GraphState)

workflow.add_node("retrieve", retrieve_node)
workflow.add_node("generate", generate_node)
workflow.add_node("plain_finish", plain_finish_node)
workflow.add_node("critic", critic_node)
workflow.add_node("rewrite", rewrite_node)
workflow.add_node("fallback", fallback_node)
workflow.add_node("finish", finish_node)

workflow.set_entry_point("retrieve")

workflow.add_edge("retrieve", "generate")

workflow.add_conditional_edges(
    "generate",
    after_generate,
    {
        "plain_finish": "plain_finish",
        "critic": "critic",
        "error_finish": END
    }
)

workflow.add_conditional_edges(
    "critic",
    should_retry,
    {
        "finish": "finish",
        "rewrite": "rewrite",
        "fallback": "fallback"
    }
)

workflow.add_edge("rewrite", "retrieve")
workflow.add_edge("plain_finish", END)
workflow.add_edge("finish", END)
workflow.add_edge("fallback", END)

graph = workflow.compile()