"""Extract metadata from chunks"""

from typing import Dict, List
from loguru import logger

class MetadataExtractor:
    """Extract and enrich chunk metadata"""

    def __init__(self, config: Dict):
        self.config = config

    def extract(self, chunk: Dict) -> Dict:
        """
        Extract additional metadata from chunk

        Args:
            chunk: Chunk dictionary

        Returns:
            Enhanced chunk with additional metadata
        """
        # Add difficulty estimation
        chunk["metadata"]["difficulty"] = self._estimate_difficulty(chunk)

        # Add content tags
        chunk["metadata"]["tags"] = self._extract_tags(chunk)

        # Add question count (for exercises)
        if chunk["chunk_type"] == "exercise":
            chunk["metadata"]["question_count"] = self._count_questions(chunk["text"])

        return chunk

    def _estimate_difficulty(self, chunk: Dict) -> str:
        """
        Estimate difficulty level based on symbols and structure

        Returns:
            One of: easy, medium, hard
        """
        symbol_count = len(chunk.get("symbols", []))
        text_length = len(chunk["text"])

        # Simple heuristic
        if symbol_count > 10 or text_length > 1000:
            return "hard"
        elif symbol_count > 5 or text_length > 500:
            return "medium"
        else:
            return "easy"

    def _extract_tags(self, chunk: Dict) -> List[str]:
        """Extract content tags"""
        tags = []
        text = chunk["text"].lower()

        # Math topic keywords
        topics = {
            "algebra": ["equation", "variable", "polynomial", "quadratic"],
            "geometry": ["triangle", "circle", "angle", "theorem"],
            "trigonometry": ["sin", "cos", "tan", "trigonometric"],
            "calculus": ["derivative", "integral", "limit"],
            "statistics": ["mean", "median", "probability", "data"],
            "arithmetic": ["fraction", "decimal", "percentage", "ratio"]
        }

        for topic, keywords in topics.items():
            if any(kw in text for kw in keywords):
                tags.append(topic)

        return tags

    def _count_questions(self, text: str) -> int:
        """Count number of questions in exercise text"""
        import re

        # Count numbered questions
        numbered = len(re.findall(r"^\d+\.", text, re.MULTILINE))

        # Count roman numeral questions
        roman = len(re.findall(r"^\([ivx]+\)", text, re.MULTILINE))

        return max(numbered, roman, 1)
