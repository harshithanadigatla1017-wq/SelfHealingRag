# Running the evaluation

## 1. Prepare
1. Start the backend (`uvicorn app:app --reload`).
2. In the web app, upload BOTH PDFs: `SQL_DDL_DML_DCL_TCL commands.pdf` and your DTN PDF.
3. Open `questions.json` and check every "answerable" question against the PDFs.
   Edit or delete any question whose answer is not actually in the documents, and
   adjust `expect_any` so it matches words your PDFs really use.
   (Questions 1-14 are written for the SQL PDF, 15-20 for the DTN PDF.)

## 2. Add a `mode` switch to the backend
The script sends `{"question": "...", "mode": "plain" | "critic" | "full"}` to `/chat`.

In your request model (routers/chat.py):

```python
class ChatRequest(BaseModel):
    question: str
    mode: str = "full"      # plain | critic | full
```

In services/workflow.py (adapt to your function names):

```python
def answer_question(question, mode="full"):
    max_retries = 2 if mode == "full" else 0

    query, best = question, None
    for attempt in range(max_retries + 1):
        chunks = retriever.get_chunks(query)
        answer = generator.generate(question, chunks)

        if mode == "plain":                      # no critic at all
            return {"answer": answer, "sources": chunks, "attempts": 1}

        verdict = critic.validate(question, answer, chunks)
        result = {"answer": answer, "sources": chunks, "attempts": attempt + 1,
                  "validation": "YES" if verdict.supported else "NO",
                  "confidence": verdict.score}
        if verdict.supported:
            return result
        best = result
        query = rewriter.rewrite(question, answer, verdict.reason)   # heal

    best["answer"] = "The uploaded document does not contain enough information to answer this question reliably."
    best["status"] = "no_supporting_context"
    return best
```

The default `mode="full"` keeps the web app working exactly as before.

## 3. Run
```bash
python run_eval.py
```
Takes a few minutes (it waits 1 s between calls to respect Gemini rate limits;
change with `--delay`). Outputs:
- `results.md`   table to paste into the README
- `results.csv`  one row per question, open it and review any answer you doubt
- `results.json` raw numbers

If all three rows come out identical, the backend is ignoring `mode`.

## 4. Be honest about the method
Accuracy is keyword-based (the answer must contain an expected term), so it is
an approximation. Read the CSV and fix grading mistakes by hand before quoting
numbers. State the test size on your resume, e.g. "on a 28-question test set".
Run it two or three times and report typical values, since LLM outputs vary.
