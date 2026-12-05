import json
import time
import google.generativeai as genai

from config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")

# temperature 0 + JSON mode: same input gives the same verdict, no fenced/garbled JSON.
CRITIC_CONFIG = {
    "temperature": 0,
    "response_mime_type": "application/json"
}

# Network errors and rate limits (429) are common on the free tier.
# Retry the API call itself with backoff before giving up.
MAX_API_TRIES = 3


REFUSAL_PHRASES = [
    "i don't have enough information",
    "i do not have enough information",
    "i don't have enough verified information",
    "i do not have enough verified information",
    "not enough information to answer",
    "the uploaded document does not contain",
    "the uploaded documents do not contain",
    "the context does not contain",
    "i cannot answer this question reliably",
    "unable to answer from the provided context",
]


def _call_critic(prompt):
    last_error = None

    for attempt in range(MAX_API_TRIES):
        try:
            response = model.generate_content(
                prompt,
                generation_config=CRITIC_CONFIG
            )

            text = (response.text or "").strip()

            if not text:
                raise ValueError("Critic returned an empty response")

            return text

        except Exception as error:
            last_error = error
            print(
                f"Critic API error (try {attempt + 1}/{MAX_API_TRIES}): "
                f"{error}"
            )

            if attempt < MAX_API_TRIES - 1:
                time.sleep(2 * (2 ** attempt))  # 2s, 4s

    raise last_error


def evaluate(question, answer, chunks):
    normalized_answer = (answer or "").strip().lower()

    # A refusal is not a validated answer.
    if any(phrase in normalized_answer for phrase in REFUSAL_PHRASES):
        return {
            "verdict": "NO",
            "confidence": 0,
            "reason": "no_supporting_context"
        }

    if not chunks or not normalized_answer:
        return {
            "verdict": "NO",
            "confidence": 0,
            "reason": "no_supporting_context"
        }

    context = "\n\n".join(chunks)

    prompt = f"""
You are a strict evaluator for a document question-answering system.

Question:
{question}

Retrieved document context:
{context}

Generated answer:
{answer}

Evaluate the answer using ONLY the retrieved context.

Rules:
1. Approve only if the answer directly addresses the question.
2. Every factual claim must be supported by the context.
3. Reject unsupported facts, guesses, irrelevant answers, and incomplete answers.
4. If the context does not contain enough information, reject the answer.
5. Do not approve a refusal as a successful answer.

Return ONLY valid JSON in this format:
{{
    "verdict": "YES",
    "confidence": 95,
    "reason": "supported"
}}

Allowed reason values:
- supported
- unsupported_answer
- no_supporting_context

Confidence must be an integer from 0 to 100.
"""

    try:
        response_text = _call_critic(prompt)
        response_text = response_text.replace("```json", "")
        response_text = response_text.replace("```", "").strip()

        result = json.loads(response_text)

        verdict = str(result.get("verdict", "NO")).upper()
        confidence = int(result.get("confidence", 0))
        reason = str(result.get("reason", "unsupported_answer"))

        if verdict != "YES":
            verdict = "NO"
            confidence = min(confidence, 40)

        if verdict == "YES":
            reason = "supported"
        elif reason not in ["unsupported_answer", "no_supporting_context"]:
            reason = "unsupported_answer"

        confidence = max(0, min(100, confidence))

        return {
            "verdict": verdict,
            "confidence": confidence,
            "reason": reason
        }

    except Exception as error:
        print("Critic evaluation error:", error)

        # Fail closed (never approve when evaluation fails), but report it as
        # a critic ERROR, not as a real "unsupported answer". Otherwise API
        # failures look like the system refusing, and pollute the metrics.
        return {
            "verdict": "NO",
            "confidence": 0,
            "reason": "critic_error"
        }