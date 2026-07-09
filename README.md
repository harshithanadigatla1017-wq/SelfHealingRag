# 🤖 Self-Healing RAG

> AI-Powered Multi-PDF Question Answering System with Self-Healing Workflow using React, FastAPI, ChromaDB, and Gemini AI.

---

## 📖 Overview

Self-Healing RAG (Retrieval-Augmented Generation) is an intelligent document question-answering system that enables users to upload one or multiple PDF documents and ask questions in natural language.

Unlike traditional RAG systems, this project integrates a **Self-Healing Workflow**, where the generated response is validated by a Critic Module before presenting the final answer to the user, improving reliability and accuracy.

---

## ✨ Features

- 📄 Multi-PDF Upload
- 🤖 AI-powered Question Answering
- 🔍 Semantic Search using ChromaDB
- 🧠 Gemini AI Response Generation
- 🛡 Self-Healing Critic Verification
- 📊 Confidence Score
- 📚 Retrieved Source Chunks
- 💬 ChatGPT-style Interface
- 📂 Current PDF Selection
- 📜 Chat History
- 📥 Download Chat
- 🗑 Clear Chat
- 🎨 Modern Responsive UI

---

## 🏗 System Architecture

```
                User
                  │
                  ▼
          Upload PDF(s)
                  │
                  ▼
        Text Extraction (PyMuPDF)
                  │
                  ▼
         Text Chunking Service
                  │
                  ▼
      Embedding Generation
                  │
                  ▼
             ChromaDB
                  │
                  ▼
        Semantic Retrieval
                  │
                  ▼
            Gemini AI
                  │
                  ▼
          Critic Validation
                  │
                  ▼
          Final AI Response
```

---

# 🛠 Tech Stack

## Frontend

- React.js
- Axios
- CSS3
- Vite

---

## Backend

- FastAPI
- Python
- Uvicorn

---

## AI & NLP

- Google Gemini AI
- Sentence Transformers

---

## Vector Database

- ChromaDB

---

## PDF Processing

- PyMuPDF (fitz)

---

## 📂 Project Structure

```
SelfHealingRag/

│
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── routers/
│   │      ├── upload.py
│   │      └── chat.py
│   │
│   ├── services/
│   │      ├── pdf_loader.py
│   │      ├── chunker.py
│   │      ├── embeddings.py
│   │      ├── vector_store.py
│   │      ├── retriever.py
│   │      ├── generator.py
│   │      ├── confidence.py
│   │      ├── critic.py
│   │      └── workflow.py
│   │
│   ├── uploads/
│   └── chroma_db/
│
├── frontend/
│   ├── src/
│   │     ├── components/
│   │     ├── context/
│   │     ├── services/
│   │     ├── App.jsx
│   │     └── main.jsx
│   │
│   ├── public/
│   └── package.json
│
└── README.md
```

---

# ⚙ Installation

## Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/self-healing-rag.git
```

```
cd self-healing-rag
```

---

## Backend Setup

```bash
cd backend
```

Create virtual environment

```bash
python -m venv venv
```

Activate

### Windows

```bash
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

Run Backend

```bash
uvicorn app:app --reload
```

Backend runs on

```
http://127.0.0.1:8000
```

---

## Frontend Setup

```bash
cd frontend
```

Install dependencies

```bash
npm install
```

Run React

```bash
npm run dev
```

Frontend

```
http://localhost:5173
```

---

# 🚀 How It Works

### Step 1

Upload one or multiple PDFs.

↓

### Step 2

PDF text is extracted.

↓

### Step 3

Text is divided into semantic chunks.

↓

### Step 4

Embeddings are generated.

↓

### Step 5

Embeddings are stored inside ChromaDB.

↓

### Step 6

User asks a question.

↓

### Step 7

Retriever finds the most relevant chunks.

↓

### Step 8

Gemini AI generates an answer.

↓

### Step 9

Critic Module validates the answer.

↓

### Step 10

Final answer with confidence score is displayed.

---

# 🧠 Self-Healing Workflow

```
Question

↓

Retriever

↓

Relevant Chunks

↓

Gemini AI

↓

Generated Answer

↓

Critic Module

↓

Confidence Score

↓

Final Answer
```

---

# 📸 Screenshots

## Landing Page

(Add Screenshot)

---

## Upload PDF

(Add Screenshot)

---

## AI Chat

(Add Screenshot)

---

## Multi-PDF Support

(Add Screenshot)

---

## Self-Healing Workflow

(Add Screenshot)

---

# 🔮 Future Enhancements

- Voice-based Question Answering
- OCR for Scanned PDFs
- Authentication & User Accounts
- PDF Summarization
- Multi-language Support
- Cloud Deployment
- Citation Highlighting
- Dark/Light Theme

---

# 📈 Advantages

- Accurate document retrieval
- Faster semantic search
- Reduced hallucination
- Reliable AI responses
- Supports multiple PDFs
- User-friendly interface

---

# 👩‍💻 Developer

**Harshitha Nadigatla**

B.Tech Computer Science & Engineering

Self-Healing RAG v2.0

---

# 📄 License

This project is developed for educational and academic purposes.

---

#  Acknowledgements

- Google Gemini AI
- ChromaDB
- FastAPI
- React
- Sentence Transformers
- PyMuPDF
- Vite

---

⭐ If you like this project, consider giving it a star on GitHub.