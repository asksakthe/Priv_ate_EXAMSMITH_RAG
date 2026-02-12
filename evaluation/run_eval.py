"""Run evaluation tests"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from evaluation.deepeval_tests import RAGEvaluator
from retrieval.retriever import Retriever
from loguru import logger
import json

def main():
    """Run evaluation"""
    logger.info("🚀 Starting RAG Evaluation")

    # Initialize retriever
    retriever = Retriever(collection_name="tn_10_maths")

    # Initialize evaluator
    evaluator = RAGEvaluator()

    # Run all tests
    results = evaluator.run_all_tests(retriever)

    # Save results
    output_file = "evaluation/results.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    logger.info(f"💾 Results saved to {output_file}")

if __name__ == "__main__":
    main()
