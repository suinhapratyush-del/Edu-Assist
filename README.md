# IIT BHU Mathematics Department RAG System

A production-ready Retrieval-Augmented Generation (RAG) system for the Department of Mathematical Sciences at IIT BHU.

## Architecture

```
backend/
├── config.py           # Central configuration
├── ingest.py           # Data ingestion pipeline
├── retriever.py        # Hybrid retrieval (Vector + BM25 + Reranker)
├── llm.py              # Groq LLM integration
├── api.py              # FastAPI endpoints
├── data/
│   ├── markdowns/      # Processed HTML markdown files
│   └── pdf_markdowns/  # Processed PDF markdown files
├── qdrant_db/          # Persistent vector store (auto-created)
└── requirements.txt

frontend/
├── app.py              # Streamlit chat UI
└── requirements.txt
```

## Tech Stack

| Component      | Technology                     |
| ----------------| --------------------------------|
| Embeddings     | BAAI/bge-large-en-v1.5         |
| Vector DB      | Qdrant (persistent local)      |
| Keyword Search | BM25                           |
| Reranker       | BAAI/bge-reranker-large        |
| LLM            | Groq (Llama 3.3 70B Versatile) |
| API            | FastAPI                        |
| UI             | Streamlit                      |

## Setup

### 1. Create virtual environment and install dependencies

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Set your Groq API key

```bash
export GROQ_API_KEY="your_groq_api_key_here"
```

You can get a free API key at [console.groq.com](https://console.groq.com).

### 3. Run the ingestion pipeline

This loads all markdown files, chunks them, generates embeddings, and stores them in Qdrant.

```bash
cd backend
source .venv/bin/activate
python ingest.py
```

This may take a few minutes on first run as it downloads the embedding model (~1.3 GB).

### 4. Start the FastAPI backend

```bash
cd backend
source .venv/bin/activate
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

### 5. Start the Streamlit frontend

In a new terminal:

```bash
cd frontend
source ../backend/.venv/bin/activate
streamlit run app.py
```

### 6. Open the UI

Visit [http://localhost:8501](http://localhost:8501) in your browser.

## API Usage

### POST /query

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "Who is the head of the department?"}'
```

Response:
```json
{
  "answer": "Prof. Subir Das is the head...",
  "sources": [
    {"filename": "MAT - Faculty..._optimized.md", "folder": "markdowns"}
  ]
}
```
