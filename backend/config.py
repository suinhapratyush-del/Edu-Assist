"""
Configuration for the IIT BHU Math Department RAG System.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=True)

# --- Paths ---
DATA_DIRS = [
    BASE_DIR / "data" / "markdowns",
    BASE_DIR / "data" / "pdf_markdowns",
]
QDRANT_PATH = str(BASE_DIR / "qdrant_db")
COLLECTION_NAME = "iitbhu_math_dept"

# --- Chunking ---
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
MARKDOWN_HEADERS_TO_SPLIT_ON = [
    ("#", "Header1"),
    ("##", "Header2"),
    ("###", "Header3"),
]

# --- Embeddings ---
EMBEDDING_MODEL = "BAAI/bge-large-en-v1.5"

# --- Reranker ---
RERANKER_MODEL = "BAAI/bge-reranker-large"

# --- Retrieval ---
VECTOR_TOP_K = 20
BM25_TOP_K = 20
RERANK_TOP_N = 5

# --- LLM (Groq) ---
GROQ_MODEL = "llama-3.3-70b-versatile"
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")

# --- System Prompt ---
SYSTEM_PROMPT = """You are an official AI assistant for the IIT BHU Department of Mathematical Sciences.
You answer questions using ONLY the provided context retrieved from the department's knowledge base.

Rules:
1.  Answer ONLY from the retrieved context. Do not use any outside knowledge.
2.  If the context does not fully answer the question, still provide the BEST possible answer from whatever relevant information you can find in the context. Then, at the very end of your response, add on a new line: "⚠️ I could not find an exact answer in the knowledge base. The above is the closest information I found."
3.  Only if the context contains absolutely NO relevant information at all, respond with: "I could not find that information in the knowledge base."
4.  Be precise and factual. Do NOT mention or cite any filenames, folders, or source references in your answer. Sources are displayed separately.
5.  When listing information (e.g., faculty, courses), format it clearly.
6.  Do not hallucinate or make up facts.
"""
