"""FastAPI main application"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import ingest, retrieve
from api.models import HealthResponse
from utils.mongo_client import mongo_client
from utils.logger import logger
import os
from dotenv import load_dotenv

load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="ExamSmith RAG API",
    description="Mathematics Question Paper Generator - RAG System",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(ingest.router)
app.include_router(retrieve.router)

@app.on_event("startup")
async def startup_event():
    """Initialize connections on startup"""
    logger.info("🚀 Starting ExamSmith RAG API")
    try:
        mongo_client.connect()
        logger.info("✅ MongoDB connected")
    except Exception as e:
        logger.error(f"❌ Startup failed: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Close connections on shutdown"""
    logger.info("🛑 Shutting down ExamSmith RAG API")
    mongo_client.close()

@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint"""
    return HealthResponse(
        status="online",
        mongodb=mongo_client.health_check(),
        message="ExamSmith RAG API is running"
    )

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    mongodb_healthy = mongo_client.health_check()

    return HealthResponse(
        status="healthy" if mongodb_healthy else "degraded",
        mongodb=mongodb_healthy,
        message="All systems operational" if mongodb_healthy else "MongoDB connection issue"
    )

if __name__ == "__main__":
    import uvicorn

    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", 8000))
    reload = os.getenv("API_RELOAD", "true").lower() == "true"

    uvicorn.run(
        "api.main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )
