"""
FastAPI endpoint for the RAG system.
"""
import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

import retriever
import llm

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(
    title="IIT BHU Math Department RAG API",
    description="Retrieval-Augmented Generation system for the Department of Mathematical Sciences, IIT BHU.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    question: str
    history: list[dict] = []


class QueryResponse(BaseModel):
    answer: str
    sources: list[dict]


@app.get("/")
def root():
    return {"message": "IIT BHU Math Department RAG API is running."}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/query", response_model=QueryResponse)
def query_rag(request: QueryRequest):
    """Main RAG query endpoint."""
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    try:
        # Retrieve
        docs = retriever.retrieve(request.question)

        if not docs:
            return QueryResponse(
                answer="I could not find that information in the knowledge base.",
                sources=[],
            )

        # Generate
        answer = llm.generate_answer(request.question, docs, request.history)

        # Extract sources
        sources = []
        seen = set()
        for doc in docs:
            key = doc.metadata.get("filename", "")
            if key not in seen:
                clean_name = key.replace(".md", "") if key.endswith(".md") else key
                sources.append({
                    "filename": clean_name or "unknown",
                    "folder": doc.metadata.get("folder", "unknown"),
                })
                seen.add(key)

        return QueryResponse(answer=answer, sources=sources)

    except Exception as e:
        logger.error(f"Error processing query: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
