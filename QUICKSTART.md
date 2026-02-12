# 🚀 ExamSmith RAG - Quick Start Guide

## Prerequisites

- Python 3.8+
- MongoDB Atlas account (or local MongoDB)
- 4GB RAM minimum

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Configure MongoDB

1. Create a MongoDB Atlas cluster (free tier works)
2. Get your connection string
3. Edit `.env` file:

```bash
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/
MONGODB_DATABASE=examsmith_rag
```

## Step 3: Ingest PDF

### Option A: Using API

```bash
# Start server
python run_server.py

# In another terminal, upload PDF
curl -X POST "http://localhost:8000/ingest" \
  -F "file=@data/raw/10th_Mathametics_English_Medium.pdf" \
  -F "config_name=tn_10_maths_ingest"
```

### Option B: Using Script

```bash
python scripts/ingest_pdf.py data/raw/10th_Mathametics_English_Medium.pdf
```

## Step 4: Build Vector Index

```bash
python scripts/build_index.py tn_10_maths
```

## Step 5: Query the System

### Option A: Using API

```bash
curl -X POST "http://localhost:8000/retrieve" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "quadratic equations",
    "top_k": 5,
    "filters": {"chapter_num": 3}
  }'
```

### Option B: Using Script

```bash
python scripts/query_rag.py "quadratic equations" 5
```

## Step 6: View API Documentation

Open browser: http://localhost:8000/docs

## Common Commands

```bash
# Check ingestion stats
curl http://localhost:8000/ingest/stats?collection_name=tn_10_maths

# Get all chapters
curl http://localhost:8000/retrieve/chapters

# Health check
curl http://localhost:8000/health

# Run tests
pytest tests/

# Run evaluation
python evaluation/run_eval.py
```

## Troubleshooting

### MongoDB Connection Failed
- Check your connection string in `.env`
- Ensure IP is whitelisted in MongoDB Atlas
- Test connection: `python -c "from utils.mongo_client import mongo_client; mongo_client.connect()"`

### PDF Ingestion Failed
- Ensure PDF is readable (not scanned image)
- Check PDF path is correct
- Verify config file exists: `configs/tn_10_maths_ingest.json`

### Vector Search Not Working
- Build index first: `python scripts/build_index.py`
- Check if chunks exist: `curl http://localhost:8000/ingest/stats`

## Next Steps

1. Customize `configs/tn_10_maths_ingest.json` for your textbook
2. Add more test cases in `evaluation/test_cases/`
3. Integrate with your frontend application
4. Deploy using Docker: `docker-compose up`
