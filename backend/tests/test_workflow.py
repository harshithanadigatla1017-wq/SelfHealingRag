"""
Tests for the self-healing loop. The language model, critic and retriever are
replaced with fakes, so these run instantly and offline.
"""
import pytest

from services import workflow
from services.generator import GenerationError


class Fakes:
    """Counts calls and plays back a scripted list of critic verdicts."""

    def __init__(self, verdicts, chunks=("chunk",)):
        self.verdicts = list(verdicts)
        self.chunks = list(chunks)
        self.generate_calls = 0
        self.critic_calls = 0
        self.rewrite_calls = 0
        self.queries = []

    def retrieve(self, query, filename=None, user_id=None, n_results=3):
        self.queries.append(query)
        return list(self.chunks)

    def generate(self, question, chunks):
        self.generate_calls += 1
        return f"answer {self.generate_calls}"

    def critic(self, question, answer, chunks):
        self.critic_calls += 1
        return self.verdicts.pop(0) if len(self.verdicts) > 1 else self.verdicts[0]

    def rewrite(self, query):
        self.rewrite_calls += 1
        return query + " rewritten"


YES = {"verdict": "YES", "confidence": 100, "reason": "ok"}
NO = {"verdict": "NO", "confidence": 0, "reason": "unsupported_answer"}
NO_CONTEXT = {"verdict": "NO", "confidence": 0, "reason": "no_supporting_context"}
CRITIC_ERROR = {"verdict": "NO", "confidence": 0, "reason": "critic_error"}


def run(monkeypatch, fakes, mode="full"):
    monkeypatch.setattr(workflow, "retrieve", fakes.retrieve)
    monkeypatch.setattr(workflow, "generate_answer", fakes.generate)
    monkeypatch.setattr(workflow, "evaluate", fakes.critic)
    monkeypatch.setattr(workflow, "rewrite_query", fakes.rewrite)

    return workflow.graph.invoke({
        "question": "what is x",
        "search_query": "what is x",
        "filename": None,
        "user_id": 1,
        "mode": mode,
        "chunks": [],
        "answer": "",
        "verdict": "NO",
        "confidence": 0,
        "critic_reason": "",
        "retries": 0,
        "attempts": 0,
        "status": "processing",
    })


def test_good_answer_passes_first_time(monkeypatch):
    fakes = Fakes([YES])
    result = run(monkeypatch, fakes)

    assert result["status"] == "validated"
    assert result["attempts"] == 1
    assert result["retries"] == 0
    assert fakes.rewrite_calls == 0


def test_bad_answer_is_healed_by_rewriting_the_query(monkeypatch):
    fakes = Fakes([NO, YES])
    result = run(monkeypatch, fakes)

    assert result["status"] == "validated"
    assert result["attempts"] == 2
    assert result["retries"] == 1
    # The second retrieval used the rewritten query.
    assert fakes.queries == ["what is x", "what is x rewritten"]


def test_gives_up_after_max_retries_with_a_refusal(monkeypatch):
    fakes = Fakes([NO])
    result = run(monkeypatch, fakes)

    assert result["status"] == "validation_failed"
    assert result["verdict"] == "NO"
    assert result["confidence"] == 0
    assert result["attempts"] == workflow.MAX_RETRIES + 1
    assert result["retries"] == workflow.MAX_RETRIES
    assert "could not generate" in result["answer"].lower()


def test_unsupported_question_is_refused_not_invented(monkeypatch):
    fakes = Fakes([NO_CONTEXT])
    result = run(monkeypatch, fakes)

    assert result["status"] == "no_supporting_context"
    assert "does not contain enough information" in result["answer"]


def test_critic_failure_stops_immediately(monkeypatch):
    fakes = Fakes([CRITIC_ERROR])
    result = run(monkeypatch, fakes)

    assert result["status"] == "critic_error"
    assert fakes.rewrite_calls == 0      # rewriting cannot fix an API outage
    assert result["attempts"] == 1


def test_generation_failure_is_reported_not_called_a_refusal(monkeypatch):
    fakes = Fakes([YES])

    def boom(question, chunks):
        raise GenerationError("rate limited")

    monkeypatch.setattr(fakes, "generate", boom)
    result = run(monkeypatch, fakes)

    assert result["status"] == "generation_error"
    assert fakes.critic_calls == 0


def test_plain_mode_skips_the_critic(monkeypatch):
    fakes = Fakes([YES])
    result = run(monkeypatch, fakes, mode="plain")

    assert result["status"] == "unvalidated"
    assert fakes.critic_calls == 0


def test_critic_mode_validates_once_without_retrying(monkeypatch):
    fakes = Fakes([NO])
    result = run(monkeypatch, fakes, mode="critic")

    assert result["status"] == "validation_failed"
    assert result["attempts"] == 1
    assert fakes.rewrite_calls == 0


def test_chat_endpoint_passes_the_user_id_to_search(client, signup, monkeypatch):
    seen = {}
    fakes = Fakes([YES])

    def spy(query, filename=None, user_id=None, n_results=3):
        seen["user_id"] = user_id
        return ["chunk"]

    monkeypatch.setattr(workflow, "retrieve", spy)
    monkeypatch.setattr(workflow, "generate_answer", fakes.generate)
    monkeypatch.setattr(workflow, "evaluate", fakes.critic)

    headers = signup("a@example.com")
    my_id = client.get("/auth/me", headers=headers).json()["user"]["id"]

    res = client.post("/chat", headers=headers, json={"question": "what is x"})

    assert res.status_code == 200
    assert res.json()["status"] == "validated"
    assert seen["user_id"] == my_id