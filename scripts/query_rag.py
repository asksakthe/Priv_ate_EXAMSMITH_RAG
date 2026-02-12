"""Script to query RAG system from command line"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from retrieval.retriever import Retriever
from loguru import logger
import json

def query_rag(query: str, top_k: int = 5, collection_name: str = "tn_10_maths"):
    """Query RAG system"""
    logger.info(f"🔍 Query: {query}")

    retriever = Retriever(collection_name=collection_name)
    results = retriever.retrieve(query, top_k=top_k)

    print(f"\n{'='*80}")
    print(f"Query: {query}")
    print(f"{'='*80}\n")

    for i, chunk in enumerate(results, 1):
        print(f"Result {i}:")
        print(f"  Chunk ID: {chunk['chunk_id']}")
        print(f"  Type: {chunk['chunk_type']}")
        print(f"  Chapter: {chunk['metadata'].get('chapter_num')} - {chunk['metadata'].get('chapter_title')}")
        print(f"  Score: {chunk.get('similarity_score', 0):.4f}")
        print(f"  Text: {chunk['text'][:200]}...")
        print()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/query_rag.py '<query>' [top_k] [collection_name]")
        sys.exit(1)

    query = sys.argv[1]
    top_k = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    collection_name = sys.argv[3] if len(sys.argv) > 3 else "tn_10_maths"

    query_rag(query, top_k, collection_name)
