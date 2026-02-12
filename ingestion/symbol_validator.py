"""Validate mathematical symbols in chunks"""

from typing import Dict, List, Tuple
from loguru import logger

class SymbolValidator:
    """Validate symbol integrity in chunks"""

    def __init__(self, config: Dict):
        self.config = config
        self.math_symbols = config.get("symbols", {}).get("math_symbols", [])
        self.operators = config.get("symbols", {}).get("operators", [])
        self.brackets = config.get("symbols", {}).get("brackets", [])

    def validate(self, chunk: Dict) -> Tuple[bool, List[str]]:
        """
        Validate chunk for symbol integrity

        Args:
            chunk: Chunk dictionary

        Returns:
            (is_valid, list of errors)
        """
        errors = []
        text = chunk["text"]

        # Check bracket balance
        if not self._check_bracket_balance(text):
            errors.append("Unbalanced brackets")

        # Check for broken equations
        if self._has_broken_equations(text):
            errors.append("Potentially broken equation")

        # Check for orphaned symbols
        orphaned = self._find_orphaned_symbols(text)
        if orphaned:
            errors.append(f"Orphaned symbols: {orphaned}")

        is_valid = len(errors) == 0

        if not is_valid:
            logger.warning(f"⚠️ Chunk {chunk['chunk_id']} validation failed: {errors}")

        return is_valid, errors

    def _check_bracket_balance(self, text: str) -> bool:
        """Check if brackets are balanced"""
        bracket_pairs = {
            '(': ')',
            '[': ']',
            '{': '}',
            '⟨': '⟩'
        }

        stack = []
        for char in text:
            if char in bracket_pairs:
                stack.append(char)
            elif char in bracket_pairs.values():
                if not stack:
                    return False
                opening = stack.pop()
                if bracket_pairs[opening] != char:
                    return False

        return len(stack) == 0

    def _has_broken_equations(self, text: str) -> bool:
        """Check for potentially broken equations"""
        import re

        # Check for equations that start but don't end
        lines = text.split("\n")
        for line in lines:
            # Line with = but no complete expression
            if "=" in line:
                # Very basic check: = should have content on both sides
                parts = line.split("=")
                if len(parts) == 2:
                    left, right = parts
                    if not left.strip() or not right.strip():
                        return True

        return False

    def _find_orphaned_symbols(self, text: str) -> List[str]:
        """Find symbols that appear alone (potential chunking errors)"""
        import re

        orphaned = []

        # Check for operators at start/end of text
        text_stripped = text.strip()
        if text_stripped and text_stripped[0] in self.operators:
            orphaned.append(f"Starts with operator: {text_stripped[0]}")

        if text_stripped and text_stripped[-1] in ['+', '-', '×', '÷']:
            orphaned.append(f"Ends with operator: {text_stripped[-1]}")

        return orphaned

    def validate_batch(self, chunks: List[Dict]) -> Dict:
        """
        Validate a batch of chunks

        Returns:
            Statistics dictionary
        """
        total = len(chunks)
        valid = 0
        invalid = 0
        all_errors = []

        for chunk in chunks:
            is_valid, errors = self.validate(chunk)
            if is_valid:
                valid += 1
            else:
                invalid += 1
                all_errors.extend(errors)

        stats = {
            "total": total,
            "valid": valid,
            "invalid": invalid,
            "error_types": list(set(all_errors))
        }

        logger.info(f"📊 Validation: {valid}/{total} chunks valid")
        return stats
