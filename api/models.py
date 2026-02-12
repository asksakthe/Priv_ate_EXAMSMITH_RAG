"""Pydantic models for API"""

from pydantic import BaseModel, Field
from typing import Optional, Dict, List

class IngestRequest(BaseModel):
    """Request model for ingestion"""
    config_name: str = Field(default="tn_10_maths_ingest", description="Config file name without .json")

class IngestResponse(BaseModel):
    """Response model for ingestion"""
    status: str
    stats: Dict
    message: str

class RetrieveRequest(BaseModel):
    """Request model for retrieval"""
    query: str = Field(..., description="Search query")
    top_k: int = Field(default=5, ge=1, le=50, description="Number of results")
    filters: Optional[Dict] = Field(default=None, description="Metadata filters")

class ChunkMetadata(BaseModel):
    """Chunk metadata model"""
    board: Optional[str] = None
    grade: Optional[int] = None
    subject: Optional[str] = None
    chapter_num: Optional[int] = None
    chapter_title: Optional[str] = None
    section: Optional[str] = None
    example_num: Optional[str] = None

class ChunkResponse(BaseModel):
    """Single chunk response"""
    chunk_id: str
    text: str
    chunk_type: str
    metadata: ChunkMetadata
    similarity_score: Optional[float] = None

class RetrieveResponse(BaseModel):
    """Response model for retrieval"""
    status: str
    query: str
    results: List[Dict]
    count: int

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    mongodb: bool
    message: str
