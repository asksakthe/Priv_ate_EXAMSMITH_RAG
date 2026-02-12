"""MongoDB connection manager with singleton pattern"""

import os
from typing import Optional
from pymongo import MongoClient
from pymongo.database import Database
from pymongo.collection import Collection
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from dotenv import load_dotenv
from loguru import logger

load_dotenv()

class MongoDBClient:
    """Singleton MongoDB client manager"""

    _instance: Optional['MongoDBClient'] = None
    _client: Optional[MongoClient] = None
    _db: Optional[Database] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self.uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
        self.db_name = os.getenv("MONGODB_DATABASE", "examsmith_rag")
        self._initialized = True

    def connect(self) -> Database:
        """
        Establish MongoDB connection with retry logic

        Returns:
            MongoDB Database instance

        Raises:
            ConnectionFailure: If connection fails
        """
        if self._client is not None and self._db is not None:
            return self._db

        try:
            self._client = MongoClient(
                self.uri,
                serverSelectionTimeoutMS=5000,
                maxPoolSize=50,
                minPoolSize=10,
                maxIdleTimeMS=45000,
                retryWrites=True,
                w='majority'
            )

            # Test connection
            self._client.admin.command('ping')
            self._db = self._client[self.db_name]

            logger.info(f"✅ Connected to MongoDB: {self.db_name}")
            return self._db

        except (ConnectionFailure, ServerSelectionTimeoutError) as e:
            logger.error(f"❌ MongoDB connection failed: {e}")
            raise ConnectionFailure(f"Failed to connect to MongoDB: {e}")

    def get_database(self) -> Database:
        """Get database instance"""
        if self._db is None:
            return self.connect()
        return self._db

    def get_collection(self, collection_name: str) -> Collection:
        """
        Get a specific collection

        Args:
            collection_name: Name of the collection

        Returns:
            MongoDB Collection instance
        """
        db = self.get_database()
        return db[collection_name]

    def close(self):
        """Close MongoDB connection"""
        if self._client:
            self._client.close()
            self._client = None
            self._db = None
            logger.info("MongoDB connection closed")

    def health_check(self) -> bool:
        """
        Check if MongoDB connection is healthy

        Returns:
            True if connection is healthy, False otherwise
        """
        try:
            if self._client is None:
                return False
            self._client.admin.command('ping')
            return True
        except Exception as e:
            logger.warning(f"MongoDB health check failed: {e}")
            return False

# Global instance
mongo_client = MongoDBClient()
