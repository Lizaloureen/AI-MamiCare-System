"""Entry point for the MamiCare FastAPI application."""

import asyncio

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import settings
from .db import close_mongo_connection, connect_to_mongo
from .rag.build_index import build_index, refresh_external_guidance
from .rag.index import build_index as build_maternal_index
from .routers import api_router
from .routers import whatsapp
import logging

logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.app_name,
    description="Maternal mental health assistant backend (MVP)",
    version="0.1",
)

origins = [
    "http://localhost:5173",
    "http://localhost:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3000",
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api")
app.include_router(whatsapp.router)  # Mount WhatsApp webhook directly (no /api prefix)


async def _refresh_rag_index() -> None:
    loop = asyncio.get_running_loop()
    try:
        await loop.run_in_executor(None, refresh_external_guidance, True)
        await loop.run_in_executor(None, build_index)
    except Exception as exc:  # pragma: no cover - best-effort logging
        print(f"[startup] failed to rebuild RAG index: {exc}")


async def _build_maternal_knowledge_index() -> None:
    """Build maternal health knowledge base from curated sources."""
    try:
        logger.info("[startup] Building maternal health knowledge index...")
        await build_maternal_index(force=False)
        logger.info("[startup] Maternal health knowledge index ready")
    except Exception as exc:
        logger.warning(f"[startup] Maternal knowledge index build failed: {exc}")
        logger.warning("[startup] Backend will continue without external knowledge base")


@app.on_event("startup")
async def on_startup() -> None:
    await connect_to_mongo()
    
    # Build maternal health knowledge index (non-blocking)
    asyncio.create_task(_build_maternal_knowledge_index())
    
    if settings.reindex_on_startup:
        asyncio.create_task(_refresh_rag_index())


@app.on_event("shutdown")
async def on_shutdown() -> None:
    await close_mongo_connection()


@app.get("/")
async def root() -> dict[str, str]:
    """Root endpoint to verify the API is running."""
    return {
        "message": "MamiCare API is running",
        "docs_url": "/docs",
        "health_check": "/health"
    }


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Basic service heartbeat endpoint used by monitoring and tests."""
    return {"status": "ok"}
