"""Read chunks from MongoDB with filters"""

from typing import List, Dict, Optional
from utils.mongo_client import MongoDBClient
from loguru import logger

class MongoReader:
    """Read chunks from MongoDB"""

    def __init__(self, collection_name: str = "math_chunks"):
        self.mongo_client = MongoDBClient()
        self.collection = self.mongo_client.get_collection(collection_name)

    def get_chunks_by_metadata(
        self,
        board: Optional[str] = None,
        grade: Optional[int] = None,
        subject: Optional[str] = None,
        chapter_num: Optional[int] = None,
        section: Optional[str] = None,
        chunk_type: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        Retrieve chunks by metadata filters

        Args:
            board: e.g., "Samacheer"
            grade: e.g., 10
            subject: e.g., "Mathematics"
            chapter_num: e.g., 1
            section: e.g., "1.1"
            chunk_type: e.g., "worked_example"
            limit: Max chunks to return

        Returns:
            List of chunk dictionaries
        """
        query = {}

        if board:
            query["metadata.board"] = board
        if grade:
            query["metadata.grade"] = grade
        if subject:
            query["metadata.subject"] = subject
        if chapter_num:
            query["metadata.chapter_num"] = chapter_num
        if section:
            query["metadata.section"] = section
        if chunk_type:
            query["chunk_type"] = chunk_type

        chunks = list(self.collection.find(query).limit(limit))

        # Convert ObjectId to string for JSON serialization
        for chunk in chunks:
            chunk["_id"] = str(chunk["_id"])

        logger.info(f"📖 Retrieved {len(chunks)} chunks with filters: {query}")
        return chunks

    def get_chunk_by_id(self, chunk_id: str) -> Optional[Dict]:
        """Get a single chunk by chunk_id"""
        chunk = self.collection.find_one({"chunk_id": chunk_id})
        if chunk:
            chunk["_id"] = str(chunk["_id"])
        return chunk

    def get_all_chapters(self, board: str, grade: int, subject: str) -> List[Dict]:
        """Get list of all chapters"""
        pipeline = [
            {
                "$match": {
                    "metadata.board": board,
                    "metadata.grade": grade,
                    "metadata.subject": subject
                }
            },
            {
                "$group": {
                    "_id": {
                        "chapter_num": "$metadata.chapter_num",
                        "chapter_title": "$metadata.chapter_title"
                    }
                }
            },
            {"$sort": {"_id.chapter_num": 1}}
        ]

        chapters = [
            {
                "chapter_num": doc["_id"]["chapter_num"],
                "chapter_title": doc["_id"]["chapter_title"]
            }
            for doc in self.collection.aggregate(pipeline)
        ]

        return chapters

    def search_text(self, query: str, limit: int = 20) -> List[Dict]:
        """Full-text search (requires text index)"""
        chunks = list(
            self.collection.find(
                {"$text": {"$search": query}},
                {"score": {"$meta": "textScore"}}
            )
            .sort([("score", {"$meta": "textScore"})])
            .limit(limit)
        )

        for chunk in chunks:
            chunk["_id"] = str(chunk["_id"])

        return chunks

    def get_all_chunks(self, limit: int = 1000) -> List[Dict]:
        """Get all chunks (for embedding)"""
        chunks = list(self.collection.find().limit(limit))

        for chunk in chunks:
            chunk["_id"] = str(chunk["_id"])

        logger.info(f"📖 Retrieved {len(chunks)} chunks")
        return chunks
