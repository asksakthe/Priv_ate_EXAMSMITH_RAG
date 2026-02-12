"""Retrieval endpoints"""

from fastapi import APIRouter, HTTPException
from api.models import RetrieveRequest, RetrieveResponse
from retrieval.retriever import Retriever
from retrieval.mongo_reader import MongoReader
from loguru import logger

router = APIRouter(prefix="/retrieve", tags=["Retrieval"])

@router.post("", response_model=RetrieveResponse)
async def retrieve_chunks(request: RetrieveRequest):
    """
    Retrieve relevant chunks using semantic search

    Args:
        request: RetrieveRequest with query and filters
    """
    try:
        logger.info(f"🔍 Retrieve request: {request.query[:50]}...")

        retriever = Retriever(collection_name="tn_10_maths")
        results = retriever.retrieve(
            query=request.query,
            top_k=request.top_k,
            filters=request.filters
        )

        return RetrieveResponse(
            status="success",
            query=request.query,
            results=results,
            count=len(results)
        )

    except Exception as e:
        logger.error(f"Retrieval failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/chapters")
async def get_chapters(
    board: str = "Samacheer",
    grade: int = 10,
    subject: str = "Mathematics",
    collection_name: str = "tn_10_maths"
):
    """Get list of all chapters"""
    try:
        reader = MongoReader(collection_name=collection_name)
        chapters = reader.get_all_chapters(board, grade, subject)
        return {
            "status": "success",
            "chapters": chapters,
            "count": len(chapters)
        }
    except Exception as e:
        logger.error(f"Failed to get chapters: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/build-index")
async def build_index(collection_name: str = "tn_10_maths"):
    """Build vector index for semantic search"""
    try:
        logger.info("🏗️ Building vector index...")
        retriever = Retriever(collection_name=collection_name)
        retriever.build_index()
        return {
            "status": "success",
            "message": "Vector index built successfully"
        }
    except Exception as e:
        logger.error(f"Index building failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
