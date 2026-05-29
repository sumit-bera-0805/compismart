"""CompiSMART FastAPI Backend.

Compares YouTube Shorts vs Instagram Reels using transcript analysis,
engagement analytics, Qdrant vector search, and Gemini 2.5 Flash RAG.
"""
import os
import sys

# Add the api-server directory to Python path
sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import database


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database on startup
    try:
        await database.get_pool()
        print("[CompiSMART] Database initialized")
    except Exception as e:
        print(f"[CompiSMART] Database init warning: {e}")
    yield
    # Cleanup on shutdown
    if database._pool:
        await database._pool.close()


app = FastAPI(
    title="CompiSMART API",
    description="AI-powered YouTube vs Instagram Reel comparison",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from routers.health import router as health_router
from routers.analyze import router as analyze_router
from routers.chat import router as chat_router

# Mount all routers under /api prefix
app.include_router(health_router, prefix="/api")
app.include_router(analyze_router, prefix="/api")
app.include_router(chat_router, prefix="/api")


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8080"))
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        app_dir=os.path.dirname(__file__),
    )
