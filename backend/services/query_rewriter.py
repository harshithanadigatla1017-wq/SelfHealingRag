
import google.generativeai as genai

from config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-2.5-flash")


def rewrite_query(question):

    prompt = f"""
Rewrite the following question into a better search query
for retrieving relevant information from PDF documents.

Preserve the original meaning.

Return ONLY the rewritten search query.

Question:
{question}
"""

    try:
        response = model.generate_content(prompt)

        rewritten = (response.text or "").strip()

        if rewritten:
            return rewritten

        return question

    except Exception as error:

        print("Query rewriting failed:", error)

        return question
