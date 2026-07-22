"""
Standalone query script for testing the RAG pipeline from the terminal.
Usage: python query.py "your question here"
"""
import sys
import logging
import retriever
import llm

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def query(question: str):
    print(f"\n🔍 Question: {question}\n")
    print("Retrieving relevant documents...")

    docs = retriever.retrieve(question)

    if not docs:
        print("\n❌ No relevant documents found.")
        return

    print(f"✅ Found {len(docs)} relevant chunks. Generating answer...\n")

    answer = llm.generate_answer(question, docs)

    print("=" * 60)
    print("ANSWER:")
    print("=" * 60)
    print(answer)
    print("\n" + "-" * 60)
    print("SOURCES:")
    print("-" * 60)
    for doc in docs:
        print(f"  📄 {doc.metadata.get('filename', '?')} ({doc.metadata.get('folder', '?')})")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python query.py \"your question here\"")
        sys.exit(1)
    query(sys.argv[1])
