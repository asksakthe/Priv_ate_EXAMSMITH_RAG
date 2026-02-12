# ExamSmith RAG - Mathematics Question Paper Generator

Production-ready RAG system for generating mathematics question papers from textbooks.

## 🎯 Features

- **Math-Specialized Chunking**: Formula-aware, step-preserving chunking
- **MongoDB Integration**: Scalable document storage with metadata indexing
- **Symbol Safety**: Validates mathematical symbols and equations
- **API-First Design**: FastAPI with OpenAPI documentation
- **DeepEval Testing**: Automated quality validation
- **Production Ready**: Logging, error handling, health checks

## 📁 Project Structure

```
examsmith-rag/
├── configs/          # JSON configurations
├── ingestion/        # PDF → MongoDB pipeline
├── retrieval/        # MongoDB → Vector search
├── api/              # FastAPI endpoints
├── evaluation/       # DeepEval tests
├── utils/            # Shared utilities
├── data/             # Raw PDFs and processed data
└── tests/            # Unit tests
```

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure MongoDB

Edit `.env` file:
```bash
MONGODB_URI=mongodb+srv://your-connection-string
MONGODB_DATABASE=examsmith_rag
```

### 3. Run API Server

```bash
python -m uvicorn api.main:app --reload
```

### 4. Ingest PDF

```bash
curl -X POST "http://localhost:8000/ingest" \
  -F "file=@data/raw/10th_Mathametics_English_Medium.pdf" \
  -F "config_name=tn_10_maths_ingest"
```

### 5. Retrieve Chunks

```bash
curl -X POST "http://localhost:8000/retrieve" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "quadratic equations",
    "filters": {
      "chapter_num": 3,
      "chunk_type": "worked_example"
    },
    "top_k": 5
  }'
```

## 📊 API Endpoints

- `POST /ingest` - Ingest PDF into MongoDB
- `GET /ingest/stats` - Get ingestion statistics
- `POST /retrieve` - Semantic search with filters
- `GET /retrieve/chapters` - List all chapters
- `GET /health` - Health check

## 🧪 Run Tests

```bash
pytest tests/
```

## 📖 Documentation

API docs available at: http://localhost:8000/docs

## 🔧 Configuration

Edit `configs/tn_10_maths_ingest.json` to customize:
- Chunking parameters
- Pattern matching rules
- Symbol validation
- Metadata extraction

## 📝 License

MIT License
