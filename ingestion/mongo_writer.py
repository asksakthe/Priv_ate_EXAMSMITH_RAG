"""Write chunks to MongoDB with indexing"""

from typing import List, Dict
from pymongo import ASCENDING, TEXT
from pymongo.errors import BulkWriteError
from utils.mongo_client import MongoDBClient
from loguru import logger
from datetime import datetime

class MongoWriter:
    """Write chunks to MongoDB"""

    def __init__(self, collection_name: str = "math_chunks"):
        self.mongo_client = MongoDBClient()
        self.collection = self.mongo_client.get_collection(collection_name)
        self._ensure_indexes()

    def _ensure_indexes(self):
        """Create indexes for efficient querying"""
        try:
            # Compound index for metadata filtering
            self.collection.create_index([
                ("metadata.board", ASCENDING),
                ("metadata.grade", ASCENDING),
                ("metadata.subject", ASCENDING),
                ("metadata.chapter_num", ASCENDING),
                ("metadata.section", ASCENDING)
            ], name="metadata_filter_idx")

            # Index for chunk type
            self.collection.create_index([("chunk_type", ASCENDING)], name="chunk_type_idx")

            # Text index for full-text search
            self.collection.create_index([("text", TEXT)], name="text_search_idx")

            # Index for chunk_id (unique)
            self.collection.create_index([("chunk_id", ASCENDING)], unique=True, name="chunk_id_idx")

            logger.info("✅ MongoDB indexes created")
        except Exception as e:
            logger.warning(f"Index creation warning: {e}")

    def write_chunks(self, chunks: List[Dict], batch_size: int = 100) -> Dict:
        """
        Write chunks to MongoDB in batches

        Args:
            chunks: List of chunk dictionaries
            batch_size: Number of chunks per batch

        Returns:
            Dict with write statistics
        """
        total = len(chunks)
        inserted = 0
        errors = []

        # Add timestamp to each chunk
        for chunk in chunks:
            chunk["ingested_at"] = datetime.utcnow()

        # Batch insert
        for i in range(0, total, batch_size):
            batch = chunks[i:i + batch_size]
            try:
                result = self.collection.insert_many(batch, ordered=False)
                inserted += len(result.inserted_ids)
                logger.info(f"✅ Inserted batch {i//batch_size + 1}: {len(result.inserted_ids)} chunks")
            except BulkWriteError as e:
                inserted += e.details['nInserted']
                errors.extend(e.details['writeErrors'])
                logger.warning(f"⚠️ Batch {i//batch_size + 1} partial insert: {e.details['nInserted']} succeeded")

        stats = {
            "total_chunks": total,
            "inserted": inserted,
            "failed": len(errors),
            "collection": self.collection.name
        }

        logger.info(f"📊 Write complete: {stats}")
        return stats

    def clear_collection(self):
        """Clear all documents from collection"""
        result = self.collection.delete_many({})
        logger.info(f"🗑️ Cleared {result.deleted_count} documents")
        return result.deleted_count

    def get_stats(self) -> Dict:
        """Get collection statistics"""
        pipeline = [
            {
                "$group": {
                    "_id": "$chunk_type",
                    "count": {"$sum": 1}
                }
            }
        ]

        type_counts = {doc["_id"]: doc["count"] for doc in self.collection.aggregate(pipeline)}

        return {
            "total_chunks": self.collection.count_documents({}),
            "by_type": type_counts,
            "collection": self.collection.name
        }
