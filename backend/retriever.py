"""
Hybrid Retriever:
- Vector search via Qdrant.
- BM25 keyword search.
- Reciprocal Rank Fusion to merge results.
- Cross-encoder reranking with BAAI/bge-reranker-large.
"""
import logging
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document
from langchain.retrievers import EnsembleRetriever
from qdrant_client import QdrantClient
from sentence_transformers import CrossEncoder

import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# Module-level caches
_qdrant_client = None
_embeddings = None
_vector_store = None
_bm25_retriever = None
_reranker = None


def _get_qdrant_client():
    global _qdrant_client
    if _qdrant_client is None:
        _qdrant_client = QdrantClient(path=config.QDRANT_PATH)
    return _qdrant_client


def _get_embeddings():
    global _embeddings
    if _embeddings is None:
        logger.info(f"Loading embedding model: {config.EMBEDDING_MODEL}")
        _embeddings = HuggingFaceEmbeddings(
            model_name=config.EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )
    return _embeddings


def _get_vector_store():
    global _vector_store
    if _vector_store is None:
        _vector_store = QdrantVectorStore(
            client=_get_qdrant_client(),
            collection_name=config.COLLECTION_NAME,
            embedding=_get_embeddings(),
        )
    return _vector_store


def _get_bm25_retriever():
    """Builds a BM25 retriever from all documents in Qdrant."""
    global _bm25_retriever
    if _bm25_retriever is None:
        logger.info("Building BM25 index from vector store...")
        client = _get_qdrant_client()
        # Scroll all points to build BM25 index
        all_docs = []
        offset = None
        while True:
            results, offset = client.scroll(
                collection_name=config.COLLECTION_NAME,
                limit=100,
                offset=offset,
                with_payload=True,
                with_vectors=False,
            )
            if not results:
                break
            for point in results:
                payload = point.payload or {}
                metadata = payload.get("metadata", {})
                page_content = payload.get("page_content", "")
                all_docs.append(Document(page_content=page_content, metadata=metadata))
            if offset is None:
                break

        logger.info(f"Built BM25 index with {len(all_docs)} documents.")
        _bm25_retriever = BM25Retriever.from_documents(all_docs, k=config.BM25_TOP_K)
    return _bm25_retriever


def _get_reranker():
    global _reranker
    if _reranker is None:
        logger.info(f"Loading reranker model: {config.RERANKER_MODEL}")
        _reranker = CrossEncoder(config.RERANKER_MODEL)
    return _reranker


def retrieve(query: str) -> list[Document]:
    """
    Hybrid retrieval pipeline:
    1. Vector search (top K) + BM25 search (top K)
    2. Ensemble via Reciprocal Rank Fusion
    3. Rerank with cross-encoder
    4. Return top N
    """
    # Vector retriever
    vs = _get_vector_store()
    vector_retriever = vs.as_retriever(search_kwargs={"k": config.VECTOR_TOP_K})

    # BM25 retriever
    bm25 = _get_bm25_retriever()

    # Ensemble (Reciprocal Rank Fusion)
    ensemble = EnsembleRetriever(
        retrievers=[vector_retriever, bm25],
        weights=[0.5, 0.5],
    )

    logger.info(f"Running hybrid retrieval for: '{query}'")
    candidates = ensemble.invoke(query)
    logger.info(f"Retrieved {len(candidates)} candidates before reranking.")

    if not candidates:
        return []

    # Rerank
    reranker = _get_reranker()
    pairs = [[query, doc.page_content] for doc in candidates]
    scores = reranker.predict(pairs)

    scored_docs = list(zip(candidates, scores))
    scored_docs.sort(key=lambda x: x[1], reverse=True)

    top_docs = [doc for doc, score in scored_docs[:config.RERANK_TOP_N]]
    logger.info(f"Returning top {len(top_docs)} reranked documents.")
    return top_docs
