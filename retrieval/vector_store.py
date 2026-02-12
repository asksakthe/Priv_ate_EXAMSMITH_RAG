"""FAISS vector store for similarity search"""

import os
import pickle
from pathlib import Path
from typing import List, Dict, Tuple
import numpy as np
import faiss
from loguru import logger

class VectorStore:
    """FAISS-based vector store"""

    def __init__(self, dimension: int = 384, index_path: str = "data/embeddings/faiss.index"):
        self.dimension = dimension
        self.index_path = Path(index_path)
        self.index = None
        self.chunk_ids = []

    def build_index(self, chunks: List[Dict]):
        """
        Build FAISS index from chunks with embeddings

        Args:
            chunks: List of chunks with 'embedding' field
        """
        logger.info(f"🏗️ Building FAISS index for {len(chunks)} chunks")

        # Extract embeddings and chunk IDs
        embeddings = np.array([chunk["embedding"] for chunk in chunks], dtype=np.float32)
        self.chunk_ids = [chunk["chunk_id"] for chunk in chunks]

        # Create FAISS index
        self.index = faiss.IndexFlatL2(self.dimension)
        self.index.add(embeddings)

        logger.info(f"✅ FAISS index built: {self.index.ntotal} vectors")

    def search(self, query_embedding: np.ndarray, top_k: int = 5) -> List[Tuple[str, float]]:
        """
        Search for similar chunks

        Args:
            query_embedding: Query embedding vector
            top_k: Number of results to return

        Returns:
            List of (chunk_id, distance) tuples
        """
        if self.index is None:
            raise ValueError("Index not built. Call build_index() first.")

        # Ensure query is 2D array
        if query_embedding.ndim == 1:
            query_embedding = query_embedding.reshape(1, -1)

        query_embedding = query_embedding.astype(np.float32)

        # Search
        distances, indices = self.index.search(query_embedding, top_k)

        # Map indices to chunk IDs
        results = [
            (self.chunk_ids[idx], float(dist))
            for idx, dist in zip(indices[0], distances[0])
        ]

        return results

    def save(self):
        """Save index to disk"""
        self.index_path.parent.mkdir(parents=True, exist_ok=True)

        # Save FAISS index
        faiss.write_index(self.index, str(self.index_path))

        # Save chunk IDs
        metadata_path = self.index_path.with_suffix('.pkl')
        with open(metadata_path, 'wb') as f:
            pickle.dump(self.chunk_ids, f)

        logger.info(f"💾 Saved index to {self.index_path}")

    def load(self):
        """Load index from disk"""
        if not self.index_path.exists():
            raise FileNotFoundError(f"Index not found: {self.index_path}")

        # Load FAISS index
        self.index = faiss.read_index(str(self.index_path))

        # Load chunk IDs
        metadata_path = self.index_path.with_suffix('.pkl')
        with open(metadata_path, 'rb') as f:
            self.chunk_ids = pickle.load(f)

        logger.info(f"📂 Loaded index from {self.index_path}: {self.index.ntotal} vectors")
