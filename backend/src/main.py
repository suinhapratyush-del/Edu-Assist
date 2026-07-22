from fastapi import FastAPI

# Placeholder for FastAPI backend application
# In Phase 3, this will:
# 1. Initialize LlamaIndex query engine
# 2. Expose a /query endpoint

app = FastAPI(title="IIT BHU Math RAG API")

@app.get("/")
def read_root():
    return {"message": "Welcome to the IIT BHU Math RAG API. Data ingestion space is ready."}

@app.post("/query")
def query_rag(question: str):
    return {"response": f"RAG query capability is not yet implemented. You asked: {question}"}
