import google.generativeai as genai

from config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-2.5-flash")


def generate_answer(question, chunks):

    context = "\n\n".join(chunks)

    prompt = f"""
You are a helpful AI assistant.

Answer ONLY from the given context.

If the answer is not present, reply:

"I don't have enough information."

Context:
{context}

Question:
{question}
"""

    response = model.generate_content(prompt)

    return response.text