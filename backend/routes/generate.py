"""
routes/generate.py
──────────────────
Handles content generation requests via SSE streaming and model listing.

Endpoints
─────────
POST /api/generate  → EventSourceResponse (SSE stream)
GET  /api/models    → JSON list of available providers and models
"""
import json
import logging
import uuid
from typing import AsyncGenerator, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sse_starlette.sse import EventSourceResponse
from sqlalchemy.ext.asyncio import AsyncSession

from ..agents.team import ContentTeam
from ..cache.memory_cache import cache
from ..config import settings
from ..db.database import get_db
from ..db.models import ContentHistory

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["generate"])


# ── Request / Response schemas ─────────────────────────────────────────────────

class GenerateRequest(BaseModel):
    """Body expected by POST /api/generate."""

    topic: str = Field(..., min_length=2, max_length=1000, description="Content topic or prompt")
    tool_type: str = Field(
        ...,
        description="Generation mode: article | blog | rewrite | paragraph",
    )
    provider: str = Field(..., description="LLM provider: groq | google")
    model_id: str = Field(..., description="Specific model identifier")
    session_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Client session identifier (auto-generated if omitted)",
    )


# ── Helpers ────────────────────────────────────────────────────────────────────

def _cache_key(req: GenerateRequest) -> str:
    """Deterministic cache key derived from generation parameters."""
    return f"{req.provider}:{req.model_id}:{req.tool_type}:{req.topic.strip().lower()}"


async def _stream_events(
    request: GenerateRequest,
    db: AsyncSession,
) -> AsyncGenerator[dict, None]:
    """
    Core generator consumed by EventSourceResponse.

    Checks the in-memory cache first; if a cached result exists, immediately
    yields a done event without running the full agent pipeline.
    Persists the final result to the database.
    """
    cache_key = _cache_key(request)

    # ── Cache hit ──────────────────────────────────────────────────────────────
    cached = cache.get(cache_key)
    if cached:
        logger.info("Cache hit for key: %s", cache_key)
        yield {
            "data": json.dumps(
                {**cached, "stage": "done", "cached": True}
            )
        }
        return

    # ── Run the agent pipeline ─────────────────────────────────────────────────
    team = ContentTeam(
        provider=request.provider,
        model_id=request.model_id,
        groq_key=settings.GROQ_API_KEY,
        gemini_key=settings.GEMINI_API_KEY,
        hf_key=settings.HF_API_KEY,
    )

    final_event: Optional[dict] = None

    async for event in team.run(topic=request.topic, tool_type=request.tool_type):
        # Forward every event to the client
        yield {"data": json.dumps(event)}

        if event.get("stage") == "done":
            final_event = event

    # ── Persist to DB ──────────────────────────────────────────────────────────
    if final_event:
        try:
            record = ContentHistory(
                id=str(uuid.uuid4()),
                session_id=request.session_id,
                tool_type=request.tool_type,
                model_provider=request.provider,
                model_id=request.model_id,
                topic=request.topic,
                content=final_event.get("content", ""),
                image_url=f"data:image/png;base64,{final_event['image_base64']}"
                if final_event.get("image_base64")
                else None,
                audio_base64=None,  # populated on demand via /voice/tts
            )
            db.add(record)
            await db.commit()
            logger.info("Persisted ContentHistory id=%s", record.id)
        except Exception as exc:
            logger.error("Failed to persist history: %s", exc, exc_info=True)
            await db.rollback()

        # ── Store in cache ─────────────────────────────────────────────────────
        try:
            cache.set(cache_key, final_event, ttl_seconds=settings.CACHE_TTL_SECONDS)
        except Exception as exc:
            logger.warning("Cache write failed: %s", exc)


# ── Routes ─────────────────────────────────────────────────────────────────────

@router.post("/generate", summary="Generate content (SSE stream)")
async def generate(
    request: GenerateRequest,
    db: AsyncSession = Depends(get_db),
) -> EventSourceResponse:
    """
    Start a multi-agent content generation pipeline.

    Streams server-sent events (SSE) to the client with stage updates:
      - researching / research_done
      - writing     / draft_done
      - editing     / edit_done
      - image
      - done  (final payload)
      - error (if a stage fails)
    """
    return EventSourceResponse(
        _stream_events(request, db),
        media_type="text/event-stream",
    )


@router.get("/models", summary="List available LLM providers and models")
async def get_models() -> dict:
    """Return all supported LLM providers and their available model IDs."""
    return {
        "providers": [
            {
                "id": "groq",
                "name": "Groq (Free)",
                "models": [
                    {"id": "llama-3.3-70b-versatile", "name": "LLaMA 3.3 70B"},
                    {"id": "llama3-8b-8192",           "name": "LLaMA 3 8B"},
                    {"id": "gemma2-9b-it",             "name": "Gemma 2 9B"},
                    {"id": "mixtral-8x7b-32768",       "name": "Mixtral 8x7B"},
                ],
            },
            {
                "id": "google",
                "name": "Google Gemini (Free)",
                "models": [
                    {"id": "gemini-2.0-flash", "name": "Gemini 2.0 Flash"},
                    {"id": "gemini-1.5-flash", "name": "Gemini 1.5 Flash"},
                ],
            },
        ]
    }
