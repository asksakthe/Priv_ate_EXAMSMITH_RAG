"""Script to ingest PDF from command line"""

import sys
import asyncio
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from ingestion.pdf_loader import PDFLoader
from ingestion.cleaner import TextCleaner
from ingestion.chunker import MathChunker
from ingestion.metadata_extractor import MetadataExtractor
from ingestion.symbol_validator import SymbolValidator
from ingestion.mongo_writer import MongoWriter
from utils.config_loader import load_config
from loguru import logger

def ingest_pdf(pdf_path: str, config_name: str = "tn_10_maths_ingest"):
    """
    Ingest a PDF file

    Args:
        pdf_path: Path to PDF file
        config_name: Config file name (without .json)
    """
    logger.info(f"📥 Starting ingestion: {pdf_path}")

    # Load config
    config = load_config(f"configs/{config_name}.json")

    # Pipeline
    loader = PDFLoader()
    pages = loader.load(pdf_path)

    cleaner = TextCleaner(config)
    cleaned_text = cleaner.clean(pages)

    chunker = MathChunker(config)
    chunks = chunker.chunk(cleaned_text)

    extractor = MetadataExtractor(config)
    chunks = [extractor.extract(chunk) for chunk in chunks]

    validator = SymbolValidator(config)
    validation_stats = validator.validate_batch(chunks)

    writer = MongoWriter(collection_name=config["dataset_name"])
    stats = writer.write_chunks(chunks)

    logger.info(f"✅ Ingestion complete!")
    logger.info(f"📊 Stats: {stats}")
    logger.info(f"🔍 Validation: {validation_stats}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/ingest_pdf.py <pdf_path> [config_name]")
        sys.exit(1)

    pdf_path = sys.argv[1]
    config_name = sys.argv[2] if len(sys.argv) > 2 else "tn_10_maths_ingest"

    ingest_pdf(pdf_path, config_name)
