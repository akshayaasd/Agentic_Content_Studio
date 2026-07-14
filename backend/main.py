"""
main.py
───────
FastAPI application entry point for Agentic Content Studio.

Startup sequence
────────────────
1. Lifespan context manager calls init_db() to create SQLite tables.
2. CORS middleware is mounted for the Vite dev server (localhost:5173).
3. All API routers are registered under their respective prefixes.
4. GET /health provides a liveness probe.

Run locally
───────────
    uvicorn backend.main:app --reload --port 8000
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db.database import init_db
from .routes.generate import router as generate_router
from .routes.history import router as history_router
from .routes.voice import router as voice_router

# ── Logging configuration ──────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# ── Lifespan: startup / shutdown hooks ────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Async context manager executed by FastAPI on startup and shutdown.

    On startup:  initialise SQLite tables via SQLAlchemy.
    On shutdown: (nothing required for SQLite / in-memory cache).
    """
    logger.info("🚀 Agentic Content Studio backend starting…")
    await init_db()
    logger.info("✅ Database initialised.")
    yield  # application runs here
    logger.info("🛑 Agentic Content Studio backend shutting down.")


# ── Application factory ────────────────────────────────────────────────────────

app = FastAPI(
    title="Agentic Content Studio",
    description=(
        "A multi-agent AI content generation platform powered by Groq, Gemini, "
        "Whisper ASR, edge-tts, and HuggingFace SDXL."
    ),
    version="1.0.0",
    docs_url="/docs",      # Swagger UI
    redoc_url="/redoc",    # ReDoc UI
    lifespan=lifespan,
)


# ── CORS ───────────────────────────────────────────────────────────────────────
# Allow the Vite frontend dev server to communicate with the API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite default dev port
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],  # needed for SSE / EventSource
)


# ── Routers ────────────────────────────────────────────────────────────────────
app.include_router(generate_router)
app.include_router(history_router)
app.include_router(voice_router)


# ── Health check ───────────────────────────────────────────────────────────────

@app.get("/health", tags=["meta"], summary="Liveness probe")
async def health_check() -> dict:
    """Simple liveness probe — returns 200 OK when the server is running."""
    return {"status": "ok", "service": "Agentic Content Studio"}
