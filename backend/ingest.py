"""
Ingestion Pipeline:
1. Recursively loads all .md files from configured data directories.
2. Chunks them using Markdown-aware + Recursive splitting.
3. Generates embeddings with BAAI/bge-large-en-v1.5.
4. Stores them in a persistent Qdrant vector database.
"""
import logging
import glob
import os
from pathlib import Path

from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_core.documents import Document
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def load_markdown_files() -> list[Document]:
    """Recursively loads all .md files from data directories."""
    documents = []
    for data_dir in config.DATA_DIRS:
        data_dir_str = str(data_dir)
        md_files = glob.glob(os.path.join(data_dir_str, "**", "*.md"), recursive=True)
        logger.info(f"Found {len(md_files)} .md files in {data_dir_str}")
        for file_path in md_files:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                if not content.strip():
                    continue
                filename = os.path.basename(file_path)
                folder = os.path.basename(os.path.dirname(file_path))
                documents.append(Document(
                    page_content=content,
                    metadata={
                        "filename": filename,
                        "folder": folder,
                        "filepath": file_path,
                    }
                ))
            except Exception as e:
                logger.error(f"Error reading {file_path}: {e}")
    logger.info(f"Total documents loaded: {len(documents)}")
    return documents


def chunk_documents(documents: list[Document]) -> list[Document]:
    """Chunks documents using Markdown headers then recursive splitting."""
    md_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=config.MARKDOWN_HEADERS_TO_SPLIT_ON,
        strip_headers=False,
    )
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
    )

    all_chunks = []
    for doc in documents:
        # First pass: split by markdown headers
        md_splits = md_splitter.split_text(doc.page_content)

        # Second pass: further split large sections
        for md_doc in md_splits:
            # Carry over file-level metadata
            md_doc.metadata.update(doc.metadata)

        sub_chunks = text_splitter.split_documents(md_splits)
        all_chunks.extend(sub_chunks)

    logger.info(f"Total chunks after splitting: {len(all_chunks)}")
    return all_chunks


def create_vector_store(chunks: list[Document]):
    """Creates embeddings and stores them in Qdrant."""
    logger.info(f"Loading embedding model: {config.EMBEDDING_MODEL}")
    embeddings = HuggingFaceEmbeddings(
        model_name=config.EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )

    # Get embedding dimension by encoding a test string
    test_embedding = embeddings.embed_query("test")
    embedding_dim = len(test_embedding)
    logger.info(f"Embedding dimension: {embedding_dim}")

    # Initialize Qdrant client
    client = QdrantClient(path=config.QDRANT_PATH)

    # Recreate collection
    if client.collection_exists(config.COLLECTION_NAME):
        client.delete_collection(config.COLLECTION_NAME)
        logger.info(f"Deleted existing collection: {config.COLLECTION_NAME}")

    client.create_collection(
        collection_name=config.COLLECTION_NAME,
        vectors_config=VectorParams(size=embedding_dim, distance=Distance.COSINE),
    )
    logger.info(f"Created collection: {config.COLLECTION_NAME}")

    # Add documents
    vector_store = QdrantVectorStore(
        client=client,
        collection_name=config.COLLECTION_NAME,
        embedding=embeddings,
    )

    logger.info("Adding chunks to vector store (this may take a while)...")
    vector_store.add_documents(chunks)
    logger.info("Ingestion complete!")
    return vector_store


def run_ingestion():
    """Main ingestion pipeline."""
    logger.info("=== Starting Ingestion Pipeline ===")
    documents = load_markdown_files()
    if not documents:
        logger.error("No documents found. Check your data directories in config.py.")
        return
    chunks = chunk_documents(documents)
    create_vector_store(chunks)
    logger.info("=== Ingestion Pipeline Complete ===")


if __name__ == "__main__":
    run_ingestion()
