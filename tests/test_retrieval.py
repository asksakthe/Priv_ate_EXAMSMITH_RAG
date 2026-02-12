"""Test retrieval pipeline"""

import pytest
from retrieval.embedder import Embedder
from retrieval.vector_store import VectorStore
import numpy as np

def test_embedder():
    """Test embedding generation"""
    embedder = Embedder()

    text = "Solve quadratic equations"
    embedding = embedder.embed_text(text)

    assert isinstance(embedding, np.ndarray)
    assert embedding.shape[0] == embedder.dimension

def test_vector_store():
    """Test vector store"""
    store = VectorStore(dimension=384)

    # Create dummy chunks
    chunks = [
        {
            "chunk_id": "test1",
            "text": "Test 1",
            "embedding": np.random.rand(384).tolist()
        },
        {
            "chunk_id": "test2",
            "text": "Test 2",
            "embedding": np.random.rand(384).tolist()
        }
    ]

    store.build_index(chunks)

    # Search
    query_embedding = np.random.rand(384)
    results = store.search(query_embedding, top_k=2)

    assert len(results) == 2
    assert all(isinstance(r[0], str) for r in results)  # chunk_id
    assert all(isinstance(r[1], float) for r in results)  # distance
