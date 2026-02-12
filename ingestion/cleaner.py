"""Text cleaning with book-specific patterns"""

import re
from typing import List, Dict
from collections import Counter
from loguru import logger

class TextCleaner:
    """Clean extracted PDF text"""

    def __init__(self, config: Dict):
        self.config = config
        self.cleaning_config = config.get("cleaning", {})

        # Compile regex patterns
        self.page_num_re = re.compile(
            self.cleaning_config.get("page_num_re", r"^(?:Page\s+)?(\d+|[ivxlcdm]+)\s*$"),
            re.IGNORECASE
        )
        self.tntextbooks_re = re.compile(r"www\.tntextbooks\.in.*$", re.IGNORECASE)
        self.indesign_re = re.compile(r"^(?:10th_Maths_.*?\.indd|Plate)\s+\d+.*$", re.IGNORECASE)

    def clean(self, pages: List[Dict]) -> str:
        """
        Clean all pages and return concatenated text

        Args:
            pages: List of page dictionaries from PDFLoader

        Returns:
            Cleaned text string
        """
        logger.info(f"🧹 Cleaning {len(pages)} pages")

        # Profile headers/footers
        headers, footers = self._profile_headers_footers(pages)

        cleaned_pages = []
        for page in pages:
            text = page["text"]

            # Clean page
            text = self._clean_page(text, headers, footers)

            if text.strip():
                cleaned_pages.append(text)

        # Concatenate all pages
        full_text = "\n\n".join(cleaned_pages)

        # Final cleanup
        full_text = self._final_cleanup(full_text)

        logger.info(f"✅ Cleaned text: {len(full_text)} characters")
        return full_text

    def _profile_headers_footers(self, pages: List[Dict]) -> tuple:
        """
        Detect repeated headers and footers across pages

        Returns:
            (set of header lines, set of footer lines)
        """
        first_lines = []
        last_lines = []

        for page in pages:
            lines = page["text"].split("\n")
            lines = [l.strip() for l in lines if l.strip()]

            if len(lines) >= 2:
                first_lines.append(lines[0])
                last_lines.append(lines[-1])

        # Find repeated patterns (appear in >30% of pages)
        threshold = len(pages) * 0.3

        header_counts = Counter(first_lines)
        footer_counts = Counter(last_lines)

        headers = {line for line, count in header_counts.items() if count > threshold}
        footers = {line for line, count in footer_counts.items() if count > threshold}

        logger.debug(f"Detected {len(headers)} header patterns, {len(footers)} footer patterns")
        return headers, footers

    def _clean_page(self, text: str, headers: set, footers: set) -> str:
        """Clean a single page"""
        lines = text.split("\n")
        cleaned_lines = []

        for i, line in enumerate(lines):
            line = line.strip()

            # Skip empty lines
            if not line:
                continue

            # Skip page numbers
            if self.page_num_re.match(line):
                continue

            # Skip TN textbooks footer
            if self.cleaning_config.get("strip_tntextbooks_footer") and self.tntextbooks_re.search(line):
                continue

            # Skip InDesign markers
            if self.cleaning_config.get("strip_indesign_lines") and self.indesign_re.match(line):
                continue

            # Skip detected headers/footers
            if i == 0 and line in headers:
                continue
            if i == len(lines) - 1 and line in footers:
                continue

            # Skip very short lines (likely artifacts)
            min_len = self.cleaning_config.get("min_line_length", 3)
            if len(line) < min_len:
                continue

            cleaned_lines.append(line)

        return "\n".join(cleaned_lines)

    def _final_cleanup(self, text: str) -> str:
        """Final text cleanup"""

        # Collapse multiple whitespaces
        if self.cleaning_config.get("collapse_whitespace", True):
            text = re.sub(r"[ \t]+", " ", text)
            text = re.sub(r"\n{3,}", "\n\n", text)

        # Remove leading/trailing whitespace
        text = text.strip()

        return text
