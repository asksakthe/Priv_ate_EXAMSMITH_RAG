"""Ingestion endpoints"""

from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from api.models import IngestResponse
from typing import Dict
import os
import tempfile

from ingestion.pdf_loader import PDFLoader
from ingestion.cleaner import TextCleaner
from ingestion.chunker import MathChunker
from ingestion.metadata_extractor import MetadataExtractor
from ingestion.symbol_validator import SymbolValidator
from ingestion.mongo_writer import MongoWriter
from utils.config_loader import load_config
from loguru import logger

router = APIRouter(prefix="/ingest", tags=["Ingestion"])

@router.post("", response_model=IngestResponse)
async def ingest_pdf(
    file: UploadFile = File(...),
    config_name: str = Form(default="tn_10_maths_ingest")
):
    """
    Ingest a PDF into MongoDB

    Args:
        file: PDF file upload
        config_name: Config file name (without .json)
    """
    try:
        logger.info(f"📥 Ingesting file: {file.filename}")

        # Load config
        config = load_config(f"configs/{config_name}.json")

        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            content = await file.read()
            tmp.write(content)
            tmp_path = tmp.name

        # Pipeline: Load → Clean → Chunk → Validate → Write
        loader = PDFLoader()
        pages = loader.load(tmp_path)

        cleaner = TextCleaner(config)
        cleaned_text = cleaner.clean(pages)

        chunker = MathChunker(config)
        chunks = chunker.chunk(cleaned_text)

        # Extract metadata
        extractor = MetadataExtractor(config)
        chunks = [extractor.extract(chunk) for chunk in chunks]

        # Validate symbols
        validator = SymbolValidator(config)
        validation_stats = validator.validate_batch(chunks)

        # Write to MongoDB
        writer = MongoWriter(collection_name=config["dataset_name"])
        stats = writer.write_chunks(chunks)

        # Add validation stats
        stats["validation"] = validation_stats

        # Cleanup
        os.unlink(tmp_path)

        logger.info(f"✅ Ingestion complete: {stats['inserted']} chunks")

        return IngestResponse(
            status="success",
            stats=stats,
            message=f"Ingested {stats['inserted']} chunks into MongoDB collection '{config['dataset_name']}'"
        )

    except FileNotFoundError as e:
        logger.error(f"Config not found: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Ingestion failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
async def get_ingest_stats(collection_name: str = "tn_10_maths"):
    """Get ingestion statistics"""
    try:
        writer = MongoWriter(collection_name=collection_name)
        stats = writer.get_stats()
        return stats
    except Exception as e:
        logger.error(f"Failed to get stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/clear")
async def clear_collection(collection_name: str = "tn_10_maths"):
    """Clear all chunks from collection"""
    try:
        writer = MongoWriter(collection_name=collection_name)
        deleted_count = writer.clear_collection()
        return {
            "status": "success",
            "deleted_count": deleted_count,
            "message": f"Cleared {deleted_count} chunks from '{collection_name}'"
        }
    except Exception as e:
        logger.error(f"Failed to clear collection: {e}")
        raise HTTPException(status_code=500, detail=str(e))
