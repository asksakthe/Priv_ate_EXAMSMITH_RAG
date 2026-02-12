"""Script to build vector index"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from retrieval.retriever import Retriever
from loguru import logger

def build_index(collection_name: str = "tn_10_maths"):
    """Build vector index for collection"""
    logger.info(f"🏗️ Building index for collection: {collection_name}")

    retriever = Retriever(collection_name=collection_name)
    retriever.build_index()

    logger.info("✅ Index built successfully!")

if __name__ == "__main__":
    collection_name = sys.argv[1] if len(sys.argv) > 1 else "tn_10_maths"
    build_index(collection_name)
