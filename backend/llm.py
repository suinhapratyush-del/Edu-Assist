"""
LLM module: Calls Groq API with retrieved context.
"""
import logging
from groq import Groq
from langchain_core.documents import Document

import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

_client = None


def _get_client():
    global _client
    if _client is None:
        if not config.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY environment variable is not set.")
        _client = Groq(api_key=config.GROQ_API_KEY)
    return _client


def format_context(docs: list[Document]) -> str:
    """Formats retrieved documents into a context string with source info."""
    context_parts = []
    for i, doc in enumerate(docs, 1):
        source = doc.metadata.get("filename", "unknown")
        folder = doc.metadata.get("folder", "unknown")
        context_parts.append(
            f"--- Source {i}: {source} (folder: {folder}) ---\n{doc.page_content}"
        )
    return "\n\n".join(context_parts)


def generate_answer(query: str, docs: list[Document], history: list[dict] = None) -> str:
    """
    Generates an answer from Groq LLM using retrieved context.
    Supports conversation history.
    """
    client = _get_client()
    context = format_context(docs)

    messages = [{"role": "system", "content": config.SYSTEM_PROMPT}]

    # Add conversation history if available
    if history:
        for msg in history:
            messages.append({"role": msg["role"], "content": msg["content"]})

    user_message = f"""Context from knowledge base:
{context}

---
User Question: {query}

Provide a detailed answer based ONLY on the context above. Cite your sources (filename and folder)."""

    messages.append({"role": "user", "content": user_message})

    logger.info(f"Sending query to Groq ({config.GROQ_MODEL})...")
    try:
        response = client.chat.completions.create(
            model=config.GROQ_MODEL,
            messages=messages,
            temperature=0.3,
            max_tokens=2048,
        )
        answer = response.choices[0].message.content
        logger.info("Response received from Groq.")
        return answer
    except Exception as e:
        logger.error(f"Groq API error: {e}")
        return f"Error generating answer: {e}"
