# Self-Healing RAG

![CI](https://github.com/harshithanadigatla1017-wq/SelfHealingRag/actions/workflows/ci.yml/badge.svg)

Ask questions about your PDFs and get answers that are checked against the source text before you see them. When an answer is not supported, the system rewrites its search query and tries again. When nothing holds up, it says so instead of guessing.

**Live demo:** https://dapper-toffee-91c184.netlify.app

You can create your own account, or use the demo account: `test@gmail.com` / `test@123`. Please do not upload private documents.

Accounts and documents are stored in Postgres, so they persist across restarts. The free server sleeps when idle, so the first request after a quiet period can take up to a minute.

![Landing page](screenshots/landing.png)
![Sign in](screenshots/signin.png)
![Verified answer](screenshots/chat.png)
![Refusal when the document does not support an answer](screenshots/refusal.png)
![Light theme](screenshots/light.png)

## Results at a glance

Measured on a 25-question test set (17 in-document, 8 out-of-scope) over two PDFs. Details and limitations are in [Evaluation](#evaluation).

- In-document questions answered correctly: 17 of 17
- Out-of-scope questions correctly refused: 8 of 8
- Corrupted answers rejected by the critic: 31 of 31 (wrong, fabricated, off-topic), with 17 of 17 correct answers approved
- Automated tests: 28 (authentication, per-user document isolation, the retry loop), run on every push by GitHub Actions against both SQLite/ChromaDB and a real Postgres with pgvector

## How it works

```mermaid
flowchart TD
    Q[Question] --> R[Retrieve this user's chunks from the vector store]
    R --> G[Generate answer with Gemini]
    G --> C{Critic: is every claim supported by the chunks?}
    C -- yes --> F[Return answer, confidence, sources]
    C -- no, retries left --> W[Rewrite search query]
    W --> R
    C -- no, retries used up --> X[Refuse: not enough information]
```

1. **Ingest.** PDFs are parsed with PyMuPDF, split into chunks, embedded, and stored with the owner's user id (pgvector on Postgres in production, ChromaDB for local development).
2. **Retrieve and generate.** The closest chunks from the signed-in user's own documents are passed to Gemini, which is instructed to answer only from them.
3. **Critique.** A second Gemini call checks the answer against the same chunks and returns a verdict, a reason, and a confidence score.
4. **Heal.** If the verdict is negative, the query is rewritten and the loop runs again, up to 2 retries. If it still fails, the system returns an explicit refusal.

The workflow is implemented as a LangGraph state machine (`backend/services/workflow.py`).

## Features

- **Verified answers.** Every answer is checked against its sources, with a "Verified" or "Not verified after N attempts" badge, a confidence badge, and collapsible source chunks.
- **Self-healing retries.** Query rewriting and up to 2 retries before an honest refusal.
- **Accounts.** Sign up and sign in with hashed passwords (bcrypt) and signed tokens (JWT, 24 hours).
- **Per-user documents.** Each account sees and searches only its own PDFs. Documents can be listed, replaced by re-uploading the same name, and deleted.
- **Light and dark themes**, and a landing page.

### Security notes

- Passwords are stored as bcrypt hashes, never in plain text.
- Wrong email and wrong password return the same error, so account existence is not revealed.
- Repeated failed sign-ins are locked out for a short time (in memory, so it resets when the server restarts).
- Every document query is filtered by the signed-in user's id. The search function refuses to run without a user id, so a missing id cannot turn into a search across everyone's files.
- Uploaded file names are reduced to a plain name, so a name like `..\..\x.pdf` cannot write outside the user's folder.
- Isolation, authentication and the retry loop are covered by automated tests.

## Tech stack

| Layer | Tools |
|---|---|
| Frontend | React, Vite, Tailwind CSS, lucide-react, Axios |
| Backend | FastAPI, Uvicorn, LangGraph |
| LLM | Google Gemini (gemini-2.5-flash) |
| Embeddings | all-MiniLM-L6-v2 (384 dimensions) through fastembed (ONNX, no PyTorch) |
| Vector store | pgvector on Postgres in production, ChromaDB for local development |
| Auth and users | bcrypt, PyJWT, Postgres in production (SQLite locally) |
| PDF parsing | PyMuPDF |
| Database hosting | Neon (serverless Postgres) |
| Testing and delivery | pytest, Docker, docker-compose, GitHub Actions |
| Deployment | Render (backend), Netlify (frontend) |

## Evaluation

The evaluation harness lives in `eval/`. It runs the same questions through three backend modes and scores the results.

| Mode | What it does |
|---|---|
| `plain` | Retrieve and generate only, no critic |
| `critic` | One pass, the critic can veto the answer, no retries |
| `full` | Critic plus the query-rewrite retry loop (the default) |

### End-to-end results (25 questions)

| Mode | Accuracy (17 in-document) | Hallucination (8 out-of-scope) | Correct refusals | Avg attempts | Avg latency |
|---|---|---|---|---|---|
| plain | 17/17 | 0/8 | 8/8 | 1.00 | 3.5 s |
| critic | 17/17 | 0/8 | 8/8 | 1.00 | 2.3 s |
| full | 17/17 | 0/8 | 8/8 | 1.64 | 4.8 s |

Accuracy is keyword-based: an answer counts as correct if it contains the expected term. Latency depends on Gemini response times and varies between runs.

### Critic test with injected errors

To test the critic independently of the generator, correct answers were corrupted and fed to it with their real retrieved context.

| Answer type | Expected | Result |
|---|---|---|
| Correct answers | approve | 17/17 |
| Wrong answers (for example, "ROLLBACK saves changes") | reject | 11/11 |
| Correct answer plus an invented fact | reject | 10/10 |
| Answer to a different question | reject | 10/10 |

### What the results mean

- The base pipeline already answered every test question correctly, so the critic and retry loop did not change end-to-end accuracy on this test set. The retry loop recovered no answers: every in-document question passed on the first attempt, and each out-of-scope question used all 3 attempts before refusing.
- The injected-error test shows the critic works as a safety net: it caught every corrupted answer without rejecting good ones.
- An early run reported false refusals that turned out to be Gemini rate-limit errors being reported as refusals. This was fixed by retrying API calls with backoff and returning explicit `critic_error` and `generation_error` statuses.

### Limitations

- Small test sets (25 questions, 31 corrupted answers) over two PDFs, from a single run. A result of 0 failures in 8 questions does not rule out a failure rate of 30% or more.
- The corruptions were fairly blunt. Subtle errors and partial answers are not covered.
- Keyword-based grading is an approximation.
- The out-of-scope questions are mostly unrelated to the documents. On-topic questions that the document does not answer are a harder test.

### Reproducing the evaluation

The API requires sign-in, so create an account in the app first and pass its credentials:

```bash
cd eval
python run_eval.py --base http://127.0.0.1:8000 --email you@example.com --password YOUR_PASSWORD --delay 8
python critic_test.py --base http://127.0.0.1:8000 --backend ../backend --email you@example.com --password YOUR_PASSWORD --delay 4
```

The test account must have the two evaluation PDFs uploaded. See `eval/README_EVAL.md` for details. Use a delay to stay under Gemini rate limits.

## Design decisions

- **Explicit state machine.** A LangGraph graph makes the retry loop, the retry limit and the exit conditions visible and testable.
- **Refusal is a feature.** If the critic cannot confirm an answer after retries, the system says it does not have enough information.
- **Fail closed, but report failures honestly.** If the critic call fails, the answer is not approved, and the response carries a `critic_error` status instead of a normal rejection.
- **Retry on API errors.** Gemini calls are retried with backoff, and temperature is set to 0 so results are repeatable.
- **Isolation in the data layer.** Ownership is stored with each chunk and enforced in one place that every query goes through (a filter in ChromaDB, a `WHERE user_id` clause in Postgres), instead of being checked in each route.
- **Persistence by configuration.** Setting `DATABASE_URL` moves accounts and chunks to Postgres with pgvector, so they survive restarts on a free host. Without it, the app uses local files. The same test suite runs against both.
- **ONNX embeddings instead of PyTorch.** The same model through fastembed uses far less memory and gives a much smaller Docker image, which makes small free servers possible.
- **Local storage.** SQLite and ChromaDB need no server, which keeps local development simple.
- **Chunking.** Text is split with LangChain's `RecursiveCharacterTextSplitter` into chunks of 500 characters with a 100-character overlap. The splitter prefers to cut at paragraph, line and sentence boundaries before cutting inside a sentence. Small chunks keep each retrieved passage focused on one idea, and the overlap makes it less likely that a definition is cut in half at a chunk boundary. With 3 chunks retrieved per question, the model sees roughly 1,500 characters of context. These values were chosen as reasonable defaults and were not tuned: I did not compare other chunk sizes against the evaluation set.
- **Retrieval.** The 3 closest chunks per query.
- **Confidence score.** The score is the critic model's self-reported confidence (0 to 100), and it is set to 0 on refusals. It is not calibrated against real accuracy.

## API

All endpoints except sign-up and sign-in need the header `Authorization: Bearer <token>`.

### Accounts
- `POST /auth/signup` with `{"email", "password"}` (password of at least 8 characters). Returns a token and the user.
- `POST /auth/login` with the same body. Returns a token and the user.
- `GET /auth/me` returns the signed-in user.

### Documents
- `POST /upload` uploads a PDF as multipart form data (field `file`). Returns the filename and number of chunks. Uploading the same file name again replaces the old copy.
- `GET /documents` lists the signed-in user's PDFs.
- `DELETE /documents/{filename}` removes one of the user's PDFs.

### `POST /chat`

Request:

```json
{
  "question": "What does DDL stand for?",
  "filename": null,
  "mode": "full"
}
```

`filename` limits the search to one of the user's documents. `mode` is `plain`, `critic` or `full` (default).

Response:

```json
{
  "question": "What does DDL stand for?",
  "answer": "DDL stands for Data Definition Language.",
  "sources": ["..."],
  "validation": "YES",
  "confidence": 100,
  "critic_reason": "supported",
  "retries": 0,
  "attempts": 1,
  "status": "validated"
}
```

`status` is one of `validated`, `no_supporting_context`, `validation_failed`, `critic_error`, `generation_error` or `unvalidated` (plain mode).

## Getting started

### Requirements
Python 3.12, Node.js 20 or later, and a Gemini API key.

### Configuration

The backend reads these environment variables:

| Variable | Purpose | Default |
|---|---|---|
| `GEMINI_API_KEY` | Gemini access (required) | none |
| `JWT_SECRET` | Signs sign-in tokens. Set a long random string. | random on every start, so everyone is signed out after a restart |
| `CORS_ORIGINS` | Comma-separated frontend URLs allowed to call the API | local Vite ports |
| `DATABASE_URL` | Postgres connection string (the database needs the pgvector extension). When set, accounts and documents are stored in Postgres. | not set: local SQLite and ChromaDB files |
| `DATA_DIR` | Folder for the user database, vector database and uploads | the backend folder |

Generate a secret with `python -c "import secrets; print(secrets.token_urlsafe(48))"`. Never commit real keys. The `.env` file is git-ignored, and `.env.example` shows the format.

### Backend

```bash
cd backend
python -m venv venv
```

Activate the environment:

```bash
# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

```bash
pip install -r requirements.txt
```

Set `GEMINI_API_KEY` and `JWT_SECRET`, and optionally `DATABASE_URL` (for example in `backend/.env`, or with `set` on Windows or `export` on macOS and Linux), then:

```bash
uvicorn app:app
```

The API runs at `http://127.0.0.1:8000`, with interactive docs at `/docs`. If port 8000 is blocked on your machine, use `--port 8001` and set `VITE_API_URL=http://127.0.0.1:8001` for the frontend. The first start downloads the embedding model once.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The app runs at `http://localhost:5173`. Set `VITE_API_URL` if the backend is not at `http://127.0.0.1:8000`.

### Run with Docker

Copy `.env.example` to `.env`, fill in the two values, then:

```bash
docker compose up --build
```

The app is at `http://localhost:8080` and the API at `http://localhost:8001`. The compose file also starts a Postgres container with pgvector, and accounts and documents are kept in a Docker volume.

### Run the tests

```bash
cd backend
pip install -r requirements-dev.txt
pytest
```

The tests use a temporary database and fake embeddings, and never call Gemini, so they run offline in a few seconds. To run them against Postgres as well, point `TEST_DATABASE_URL` at an empty test database that has the pgvector extension (the tests wipe its tables).

## Project structure

```
SelfHealingRag/
├── .github/workflows/ci.yml       tests, frontend build, Docker build
├── docker-compose.yml
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── migrate_assign_owner.py    one-time helper for old, ownerless ChromaDB documents
│   ├── routers/
│   │   ├── auth.py
│   │   ├── upload.py
│   │   └── chat.py
│   ├── services/
│   │   ├── security.py
│   │   ├── users.py
│   │   ├── db.py              Postgres connection and schema
│   │   ├── pg_store.py        pgvector storage and search
│   │   ├── pdf_loader.py
│   │   ├── chunker.py
│   │   ├── embeddings.py
│   │   ├── vector_store.py
│   │   ├── retriever.py
│   │   ├── generator.py
│   │   ├── critic.py
│   │   ├── query_rewriter.py
│   │   └── workflow.py
│   └── tests/
├── frontend/
│   ├── Dockerfile
│   └── src/
│       ├── components/    Landing, AuthPage, Sidebar, ChatBox
│       ├── services/      api.js
│       └── App.jsx
├── eval/
│   ├── questions.json
│   ├── run_eval.py
│   ├── critic_test.py
│   └── README_EVAL.md
└── README.md
```

## Known limitations and roadmap

- The sign-in token is kept in the browser's local storage, and the sign-in lockout is held in memory, so it resets when the server restarts. A production version would use httpOnly cookies and a shared store.
- The free servers sleep when idle (Render and Neon), so the first request after a quiet period is slow. Data is not lost.
- Uploaded PDF files are not kept in the cloud: only their extracted text chunks are stored in Postgres. The original files live on the server's temporary disk.
- The pgvector search is exact (no index), which is fine for a small number of chunks per user. Larger scale would need an approximate index.
- Scanned PDFs are not supported yet. OCR is the next step.
- The confidence score is not calibrated. Calibrating it against real accuracy is planned.
- The evaluation set is small. Harder sets, including on-topic questions the document does not answer, are planned.
- Migration from the deprecated `google.generativeai` package to `google.genai` is planned.

## Author

Harshitha Nadigatla, B.Tech Computer Science and Engineering

## License

Developed for educational purposes.