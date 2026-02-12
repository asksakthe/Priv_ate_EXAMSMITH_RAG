"""PDF text extraction using pypdf"""

from pathlib import Path
from typing import List, Dict
from pypdf import PdfReader
from loguru import logger

class PDFLoader:
    """Extract text from PDF files"""

    def __init__(self):
        self.reader = None

    def load(self, pdf_path: str) -> List[Dict[str, any]]:
        """
        Load PDF and extract text page by page

        Args:
            pdf_path: Path to PDF file

        Returns:
            List of dictionaries with page_num and text

        Raises:
            FileNotFoundError: If PDF doesn't exist
            Exception: If PDF reading fails
        """
        path = Path(pdf_path)

        if not path.exists():
            logger.error(f"PDF file not found: {pdf_path}")
            raise FileNotFoundError(f"PDF not found: {pdf_path}")

        try:
            self.reader = PdfReader(str(path))
            total_pages = len(self.reader.pages)

            logger.info(f"📄 Loading PDF: {path.name} ({total_pages} pages)")

            pages = []
            for page_num, page in enumerate(self.reader.pages, start=1):
                text = page.extract_text()

                if text.strip():
                    pages.append({
                        "page_num": page_num,
                        "text": text
                    })
                else:
                    logger.warning(f"⚠️ Page {page_num} is empty or unreadable")

            logger.info(f"✅ Extracted {len(pages)} pages from PDF")
            return pages

        except Exception as e:
            logger.error(f"❌ Failed to read PDF: {e}")
            raise

    def get_metadata(self) -> Dict:
        """Get PDF metadata"""
        if self.reader is None:
            return {}

        metadata = self.reader.metadata
        return {
            "title": metadata.get("/Title", ""),
            "author": metadata.get("/Author", ""),
            "subject": metadata.get("/Subject", ""),
            "creator": metadata.get("/Creator", ""),
            "producer": metadata.get("/Producer", ""),
            "creation_date": str(metadata.get("/CreationDate", "")),
        }
