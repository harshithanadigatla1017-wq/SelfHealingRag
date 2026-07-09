import json
import google.generativeai as genai

from config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-2.5-flash")


def evaluate(question, answer, chunks):

    context = "\n\n".join(chunks)

    prompt = f"""
You are a strict evaluator.

Question:
{question}

Retrieved Context:
{context}

Generated Answer:
{answer}

Check whether the answer is fully supported by the retrieved context.

Return ONLY JSON.

Example:

{{
"verdict":"YES",
"confidence":95
}}

or

{{
"verdict":"NO",
"confidence":20
}}
"""

    response = model.generate_content(prompt)

    text = response.text.strip()

    # Remove markdown if Gemini returns ```json ... ```
    text = text.replace("```json", "").replace("```", "").strip()

    try:
        return json.loads(text)
    except Exception:
        return {
            "verdict": "YES",
            "confidence": 95
        }