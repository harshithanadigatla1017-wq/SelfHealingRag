import time
import google.generativeai as genai

from config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-2.5-flash")

# temperature 0: the same question and context give the same answer,
# which makes evaluation runs comparable.
GENERATION_CONFIG = {"temperature": 0}

# Rate limits (429) and network errors are common on the free tier.
MAX_API_TRIES = 3


class GenerationError(Exception):
    """The language model call failed. This is NOT a refusal."""


def generate_answer(question, chunks):
    # No retrieved context is a genuine "cannot answer", not an error.
    if not chunks:
        return "I don't have enough information."

    context = "\n\n".join(chunks)

    prompt = f"""
You are an intelligent document question-answering assistant.

Answer the user's question using the provided document context.

IMPORTANT RULES:
1. Read all the provided context carefully.
2. Identify information relevant to the question.
3. Give a clear and direct answer when relevant information is available.
4. Do not refuse to answer if the context contains useful information.
5. Do not invent facts or use outside knowledge.
6. If the context genuinely does not contain the answer, respond:
   "I don't have enough information."
7. Keep the answer easy to understand.
8. Use bullet points when they make the answer clearer.

Document Context:
{context}

User Question:
{question}

Answer:
"""

    last_error = None

    for attempt in range(MAX_API_TRIES):
        try:
            response = model.generate_content(
                prompt,
                generation_config=GENERATION_CONFIG
            )

            text = (response.text or "").strip()

            if not text:
                raise ValueError("Model returned an empty response")

            return text

        except Exception as error:
            last_error = error
            print(
                f"Answer generation error (try {attempt + 1}/{MAX_API_TRIES}): "
                f"{error}"
            )

            if attempt < MAX_API_TRIES - 1:
                time.sleep(2 * (2 ** attempt))  # 2s, 4s

    # Do not disguise an API failure as "I don't have enough information."
    raise GenerationError(str(last_error))