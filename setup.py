"""Setup script for ExamSmith RAG"""

from setuptools import setup, find_packages

setup(
    name="examsmith-rag",
    version="1.0.0",
    description="Mathematics Question Paper Generator - RAG System",
    author="ExamSmith Team",
    packages=find_packages(),
    install_requires=[
        "fastapi==0.109.0",
        "uvicorn[standard]==0.27.0",
        "pydantic==2.5.3",
        "pymongo==4.6.1",
        "pypdf==3.17.4",
        "sentence-transformers==2.3.1",
        "torch==2.1.2",
        "numpy==1.24.3",
        "faiss-cpu==1.7.4",
        "python-dotenv==1.0.0",
        "loguru==0.7.2",
        "deepeval==0.21.0",
        "pytest==7.4.4",
    ],
    python_requires=">=3.8",
)
