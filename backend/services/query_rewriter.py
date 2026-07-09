import google.generativeai as genai
from config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel("gemini-2.5-flash")

def rewrite_query(question):

    prompt = f"""
Rewrite the following user question into a better search query.

Only return the rewritten query.

Question:

{question}
"""

    response = model.generate_content(prompt)

    return response.text.strip()