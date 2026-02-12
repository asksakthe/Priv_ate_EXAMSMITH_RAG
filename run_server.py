"""Quick start script to run the API server"""

import uvicorn
import os
from dotenv import load_dotenv

load_dotenv()

if __name__ == "__main__":
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", 8000))

    print(f"""
    ╔══════════════════════════════════════════════════╗
    ║         ExamSmith RAG API Server                 ║
    ╚══════════════════════════════════════════════════╝

    🚀 Starting server at http://{host}:{port}
    📚 API Docs: http://{host}:{port}/docs
    📖 ReDoc: http://{host}:{port}/redoc

    Press CTRL+C to stop
    """)

    uvicorn.run(
        "api.main:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
