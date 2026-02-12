"""Test ingestion pipeline"""

import pytest
from ingestion.pdf_loader import PDFLoader
from ingestion.cleaner import TextCleaner
from ingestion.chunker import MathChunker
from utils.config_loader import load_config

@pytest.fixture
def config():
    """Load test config"""
    return load_config("configs/tn_10_maths_ingest.json")

def test_pdf_loader():
    """Test PDF loading"""
    loader = PDFLoader()
    # Add test PDF path here
    # pages = loader.load("data/raw/test.pdf")
    # assert len(pages) > 0

def test_text_cleaner(config):
    """Test text cleaning"""
    cleaner = TextCleaner(config)

    test_pages = [
        {"page_num": 1, "text": "www.tntextbooks.in\nChapter 1\nTest content\n123"},
        {"page_num": 2, "text": "More content\nwww.tntextbooks.in"}
    ]

    cleaned = cleaner.clean(test_pages)

    assert "www.tntextbooks.in" not in cleaned
    assert "Chapter 1" in cleaned
    assert "Test content" in cleaned

def test_chunker(config):
    """Test chunking"""
    chunker = MathChunker(config)

    test_text = """
    Chapter 1

    Example 1.1
    Solve the equation x² + 5x + 6 = 0

    Solution:
    Using factorization method
    x² + 5x + 6 = (x + 2)(x + 3) = 0
    Therefore x = -2 or x = -3
    """

    chunks = chunker.chunk(test_text)

    assert len(chunks) > 0
    assert all("chunk_id" in chunk for chunk in chunks)
    assert all("text" in chunk for chunk in chunks)
    assert all("chunk_type" in chunk for chunk in chunks)
