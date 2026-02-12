"""Main retrieval orchestrator"""

from typing import List, Dict, Optional
from .mongo_reader import MongoReader
from .embedder import Embedder
from .vector_store import VectorStore
from loguru import logger

class Retriever:
    """Orchestrate retrieval with semantic search + metadata filtering"""

    def __init__(
        self,
        collection_name: str = "tn_10_maths",
        embedding_model: str = None,
        index_path: str = "data/embeddings/faiss.index"
    ):
        self.mongo_reader = MongoReader(collection_name)
        self.embedder = Embedder(embedding_model)
        self.vector_store = VectorStore(
            dimension=self.embedder.dimension,
            index_path=index_path
        )

        # Try to load existing index
        try:
            self.vector_store.load()
            logger.info("✅ Loaded existing vector index")
        except FileNotFoundError:
            logger.warning("⚠️ No existing index found. Call build_index() first.")

    def build_index(self):
        """Build vector index from MongoDB chunks"""
        logger.info("🏗️ Building vector index from MongoDB")

        # Get all chunks
        chunks = self.mongo_reader.get_all_chunks()

        # Generate embeddings
        chunks = self.embedder.embed_chunks(chunks)

        # Build FAISS index
        self.vector_store.build_index(chunks)

        # Save index
        self.vector_store.save()

        logger.info("✅ Index built and saved")

    def retrieve(
        self,
        query: str,
        top_k: int = 5,
        filters: Optional[Dict] = None
    ) -> List[Dict]:
        """
        Retrieve relevant chunks

        Args:
            query: Search query
            top_k: Number of results
            filters: Metadata filters (chapter_num, chunk_type, etc.)

        Returns:
            List of chunk dictionaries with scores
        """
        logger.info(f"🔍 Retrieving for query: '{query[:50]}...'")

        # Generate query embedding
        query_embedding = self.embedder.embed_text(query)

        # Search vector store
        results = self.vector_store.search(query_embedding, top_k=top_k * 2)  # Get more for filtering

        # Get chunks from MongoDB
        chunk_ids = [chunk_id for chunk_id, _ in results]
        chunks = []

        for chunk_id, distance in results:
            chunk = self.mongo_reader.get_chunk_by_id(chunk_id)
            if chunk:
                chunk["similarity_score"] = 1 / (1 + distance)  # Convert distance to similarity
                chunks.append(chunk)

        # Apply metadata filters
        if filters:
            chunks = self._apply_filters(chunks, filters)

        # Limit to top_k
        chunks = chunks[:top_k]

        logger.info(f"✅ Retrieved {len(chunks)} chunks")
        return chunks

    def _apply_filters(self, chunks: List[Dict], filters: Dict) -> List[Dict]:
        """Apply metadata filters to chunks"""
        filtered = []

        for chunk in chunks:
            metadata = chunk.get("metadata", {})

            # Check each filter
            match = True
            for key, value in filters.items():
                if metadata.get(key) != value:
                    match = False
                    break

            if match:
                filtered.append(chunk)

        return filtered
