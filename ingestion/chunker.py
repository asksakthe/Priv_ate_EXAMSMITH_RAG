"""Math-aware chunking with formula protection"""

import re
import hashlib
from typing import List, Dict, Tuple
from loguru import logger

class MathChunker:
    """Chunk text with math-specific awareness"""

    def __init__(self, config: Dict):
        self.config = config
        self.chunking_config = config.get("chunking", {})
        self.patterns = config.get("patterns", {})
        self.metadata = config.get("metadata", {})

        self.max_tokens = self.chunking_config.get("max_chunk_tokens", 512)
        self.overlap_tokens = self.chunking_config.get("overlap_tokens", 50)

        # Compile patterns
        self._compile_patterns()

    def _compile_patterns(self):
        """Compile all regex patterns"""
        self.chapter_re = [re.compile(p, re.IGNORECASE) for p in self.patterns.get("chapter_title_patterns", [])]
        self.section_re = [re.compile(p) for p in self.patterns.get("section_patterns", [])]
        self.example_re = [re.compile(p, re.IGNORECASE) for p in self.patterns.get("example_patterns", [])]
        self.exercise_re = [re.compile(p, re.IGNORECASE) for p in self.patterns.get("exercise_patterns", [])]
        self.solution_re = [re.compile(p, re.IGNORECASE) for p in self.patterns.get("solution_patterns", [])]
        self.note_re = [re.compile(p, re.IGNORECASE) for p in self.patterns.get("note_patterns", [])]
        self.activity_re = [re.compile(p, re.IGNORECASE) for p in self.patterns.get("activity_patterns", [])]

    def chunk(self, text: str) -> List[Dict]:
        """
        Main chunking pipeline

        Args:
            text: Cleaned text from TextCleaner

        Returns:
            List of chunk dictionaries
        """
        logger.info("✂️ Starting math-aware chunking")

        # Split into blocks (paragraphs)
        blocks = self._split_into_blocks(text)
        logger.debug(f"Split into {len(blocks)} blocks")

        # Detect structure
        structured_blocks = self._detect_structure(blocks)
        logger.debug(f"Detected structure for {len(structured_blocks)} blocks")

        # Create chunks
        chunks = self._create_chunks(structured_blocks)
        logger.info(f"✅ Created {len(chunks)} chunks")

        return chunks

    def _split_into_blocks(self, text: str) -> List[str]:
        """Split text into paragraph blocks"""
        # Split on double newlines
        blocks = re.split(r"\n\n+", text)

        # Filter empty blocks
        blocks = [b.strip() for b in blocks if b.strip()]

        return blocks

    def _detect_structure(self, blocks: List[str]) -> List[Dict]:
        """
        Detect structural elements in blocks

        Returns:
            List of dicts with block text and metadata
        """
        structured = []
        current_chapter = None
        current_section = None
        current_example = None

        for block in blocks:
            block_info = {
                "text": block,
                "chapter_num": current_chapter,
                "section": current_section,
                "example_num": current_example,
                "role": self._detect_block_role(block)
            }

            # Update context
            chapter_match = self._match_any(self.chapter_re, block)
            if chapter_match:
                try:
                    current_chapter = int(chapter_match.group(1))
                    block_info["chapter_num"] = current_chapter
                    block_info["chapter_title"] = block.strip()
                except:
                    pass

            section_match = self._match_any(self.section_re, block)
            if section_match:
                current_section = section_match.group(1)
                block_info["section"] = current_section

            example_match = self._match_any(self.example_re, block)
            if example_match:
                current_example = example_match.group(1)
                block_info["example_num"] = current_example

            structured.append(block_info)

        return structured

    def _detect_block_role(self, block: str) -> str:
        """
        Detect the role/type of a block

        Returns:
            One of: concept, formula, worked_example, exercise, activity
        """
        # Check for examples
        if self._match_any(self.example_re, block):
            return "worked_example"

        # Check for exercises
        if self._match_any(self.exercise_re, block):
            return "exercise"

        # Check for activities
        if self._match_any(self.activity_re, block):
            return "activity"

        # Check for formulas (high density of math symbols)
        if self._is_formula_heavy(block):
            return "formula"

        # Default to concept
        return "concept"

    def _is_formula_heavy(self, text: str) -> bool:
        """Check if text is formula-heavy"""
        math_symbols = self.config.get("symbols", {}).get("math_symbols", [])
        operators = self.config.get("symbols", {}).get("operators", [])

        all_symbols = math_symbols + operators

        # Count math symbols
        symbol_count = sum(text.count(sym) for sym in all_symbols)

        # Check density
        if len(text) == 0:
            return False

        density = symbol_count / len(text)
        return density > 0.05  # More than 5% math symbols

    def _create_chunks(self, structured_blocks: List[Dict]) -> List[Dict]:
        """Create final chunks from structured blocks"""
        chunks = []
        current_chunk_blocks = []
        current_tokens = 0

        for block_info in structured_blocks:
            block_text = block_info["text"]
            block_tokens = self._estimate_tokens(block_text)

            # Check if adding this block exceeds max tokens
            if current_tokens + block_tokens > self.max_tokens and current_chunk_blocks:
                # Finalize current chunk
                chunk = self._finalize_chunk(current_chunk_blocks)
                chunks.append(chunk)

                # Start new chunk with overlap
                current_chunk_blocks = self._get_overlap_blocks(current_chunk_blocks)
                current_tokens = sum(self._estimate_tokens(b["text"]) for b in current_chunk_blocks)

            # Add block to current chunk
            current_chunk_blocks.append(block_info)
            current_tokens += block_tokens

        # Finalize last chunk
        if current_chunk_blocks:
            chunk = self._finalize_chunk(current_chunk_blocks)
            chunks.append(chunk)

        return chunks

    def _finalize_chunk(self, blocks: List[Dict]) -> Dict:
        """Create final chunk dictionary"""
        # Combine text
        text = "\n\n".join(b["text"] for b in blocks)

        # Extract metadata from first block
        first_block = blocks[0]

        # Generate chunk ID
        chunk_id = self._generate_chunk_id(text)

        # Extract symbols
        symbols = self._extract_symbols_block(text)

        # Determine chunk type (most common role)
        roles = [b["role"] for b in blocks]
        chunk_type = max(set(roles), key=roles.count)

        chunk = {
            "chunk_id": chunk_id,
            "text": text,
            "chunk_type": chunk_type,
            "metadata": {
                "board": self.metadata.get("board"),
                "grade": self.metadata.get("grade"),
                "subject": self.metadata.get("subject"),
                "chapter_num": first_block.get("chapter_num"),
                "chapter_title": first_block.get("chapter_title", ""),
                "section": first_block.get("section"),
                "example_num": first_block.get("example_num"),
            },
            "symbols": symbols,
            "token_count": self._estimate_tokens(text)
        }

        return chunk

    def _get_overlap_blocks(self, blocks: List[Dict]) -> List[Dict]:
        """Get last N blocks for overlap"""
        if not blocks:
            return []

        # Take last blocks that fit in overlap_tokens
        overlap_blocks = []
        tokens = 0

        for block in reversed(blocks):
            block_tokens = self._estimate_tokens(block["text"])
            if tokens + block_tokens <= self.overlap_tokens:
                overlap_blocks.insert(0, block)
                tokens += block_tokens
            else:
                break

        return overlap_blocks

    def _estimate_tokens(self, text: str) -> int:
        """Rough token estimation (1 token ≈ 4 chars)"""
        return len(text) // 4

    def _generate_chunk_id(self, text: str) -> str:
        """Generate unique chunk ID"""
        hash_obj = hashlib.md5(text.encode('utf-8'))
        return hash_obj.hexdigest()[:16]

    def _extract_symbols_block(self, text: str) -> List[str]:
        """Extract math symbols from text"""
        math_symbols = self.config.get("symbols", {}).get("math_symbols", [])
        operators = self.config.get("symbols", {}).get("operators", [])

        found_symbols = []
        for symbol in math_symbols + operators:
            if symbol in text:
                found_symbols.append(symbol)

        return list(set(found_symbols))

    def _match_any(self, patterns: List, text: str):
        """Try to match any pattern"""
        for pattern in patterns:
            match = pattern.search(text)
            if match:
                return match
        return None
