"""DeepEval test suite for RAG validation"""

from deepeval import assert_test
from deepeval.test_case import LLMTestCase
from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric, ContextualRelevancyMetric
from typing import List, Dict
import json
from pathlib import Path
from loguru import logger

class RAGEvaluator:
    """Evaluate RAG system using DeepEval"""

    def __init__(self, test_cases_dir: str = "evaluation/test_cases"):
        self.test_cases_dir = Path(test_cases_dir)
        self.metrics = {
            "relevancy": AnswerRelevancyMetric(threshold=0.7),
            "faithfulness": FaithfulnessMetric(threshold=0.7),
            "contextual": ContextualRelevancyMetric(threshold=0.7)
        }

    def load_test_cases(self, test_file: str) -> List[Dict]:
        """Load test cases from JSON file"""
        file_path = self.test_cases_dir / test_file

        if not file_path.exists():
            logger.warning(f"Test file not found: {file_path}")
            return []

        with open(file_path, 'r', encoding='utf-8') as f:
            test_cases = json.load(f)

        logger.info(f"📋 Loaded {len(test_cases)} test cases from {test_file}")
        return test_cases

    def test_formula_integrity(self, retriever):
        """Test if formulas are retrieved intact"""
        test_cases = self.load_test_cases("formula_integrity.json")

        results = []
        for test_case in test_cases:
            query = test_case["query"]
            expected_formula = test_case["expected_formula"]

            # Retrieve chunks
            chunks = retriever.retrieve(query, top_k=3)

            # Check if formula is present
            found = any(expected_formula in chunk["text"] for chunk in chunks)

            results.append({
                "query": query,
                "expected": expected_formula,
                "found": found,
                "chunks": len(chunks)
            })

        passed = sum(1 for r in results if r["found"])
        logger.info(f"✅ Formula Integrity: {passed}/{len(results)} passed")

        return results

    def test_retrieval_accuracy(self, retriever):
        """Test retrieval accuracy"""
        test_cases = self.load_test_cases("retrieval_accuracy.json")

        results = []
        for test_case in test_cases:
            query = test_case["query"]
            expected_chapter = test_case["expected_chapter"]
            expected_type = test_case.get("expected_type")

            # Retrieve chunks
            chunks = retriever.retrieve(query, top_k=5)

            # Check if correct chapter is retrieved
            correct_chapter = any(
                chunk["metadata"].get("chapter_num") == expected_chapter
                for chunk in chunks
            )

            # Check chunk type if specified
            correct_type = True
            if expected_type:
                correct_type = any(
                    chunk["chunk_type"] == expected_type
                    for chunk in chunks
                )

            results.append({
                "query": query,
                "expected_chapter": expected_chapter,
                "correct_chapter": correct_chapter,
                "correct_type": correct_type,
                "passed": correct_chapter and correct_type
            })

        passed = sum(1 for r in results if r["passed"])
        logger.info(f"✅ Retrieval Accuracy: {passed}/{len(results)} passed")

        return results

    def test_worked_example_accuracy(self, retriever):
        """Test if worked examples are retrieved correctly"""
        test_cases = self.load_test_cases("worked_example_accuracy.json")

        results = []
        for test_case in test_cases:
            query = test_case["query"]

            # Retrieve with filter for worked examples
            chunks = retriever.retrieve(
                query,
                top_k=5,
                filters={"chunk_type": "worked_example"}
            )

            # Check if examples contain solution steps
            has_solution = any(
                "solution" in chunk["text"].lower() or "answer" in chunk["text"].lower()
                for chunk in chunks
            )

            results.append({
                "query": query,
                "chunks_retrieved": len(chunks),
                "has_solution": has_solution,
                "passed": len(chunks) > 0 and has_solution
            })

        passed = sum(1 for r in results if r["passed"])
        logger.info(f"✅ Worked Example Accuracy: {passed}/{len(results)} passed")

        return results

    def run_all_tests(self, retriever):
        """Run all test suites"""
        logger.info("🧪 Running all DeepEval tests")

        results = {
            "formula_integrity": self.test_formula_integrity(retriever),
            "retrieval_accuracy": self.test_retrieval_accuracy(retriever),
            "worked_example_accuracy": self.test_worked_example_accuracy(retriever)
        }

        # Calculate overall pass rate
        total_tests = sum(len(v) for v in results.values())
        total_passed = sum(
            sum(1 for r in results["formula_integrity"] if r["found"]),
            sum(1 for r in results["retrieval_accuracy"] if r["passed"]),
            sum(1 for r in results["worked_example_accuracy"] if r["passed"])
        )

        pass_rate = (total_passed / total_tests * 100) if total_tests > 0 else 0

        logger.info(f"📊 Overall Pass Rate: {pass_rate:.1f}% ({total_passed}/{total_tests})")

        return results
