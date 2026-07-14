"""
routes/voice.py
───────────────
Voice-related endpoints: speech-to-text (ASR) and text-to-speech (TTS).

Endpoints
─────────
POST /api/voice/transcribe   multipart audio file → {"text": str}
POST /api/voice/tts          {"text": str, "voice": str} → {"audio_base64": str}
"""
import logging
from typing import Optional

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from ..agents.voice_agent import DEFAULT_VOICE, VoiceAgent
from ..config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/voice", tags=["voice"])


# ── Lazy singleton: built once and reused across requests ──────────────────────
_voice_agent: Optional[VoiceAgent] = None


def _get_voice_agent() -> VoiceAgent:
    """Return a cached VoiceAgent instance, creating it on first call."""
    global _voice_agent
    if _voice_agent is None:
        if not settings.GROQ_API_KEY:
            raise HTTPException(
                status_code=503,
                detail="GROQ_API_KEY is not configured — voice features unavailable.",
            )
        _voice_agent = VoiceAgent(groq_api_key=settings.GROQ_API_KEY)
    return _voice_agent


# ── Request schemas ────────────────────────────────────────────────────────────

class TTSRequest(BaseModel):
    """Body expected by POST /api/voice/tts."""

    text: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="Text to convert to speech",
    )
    voice: str = Field(
        default=DEFAULT_VOICE,
        description="edge-tts voice name (e.g. en-US-JennyNeural)",
    )


# ── Routes ─────────────────────────────────────────────────────────────────────

@router.post("/transcribe", summary="Transcribe audio to text (Groq Whisper)")
async def transcribe(
    audio: UploadFile = File(..., description="Audio file (webm, mp3, wav, ogg…)"),
) -> dict:
    """
    Accepts a multipart audio upload and returns the transcribed text.

    Response:
    ```json
    {"text": "transcribed words..."}
    ```
    """
    logger.info(
        "Transcribe request | filename=%s content_type=%s",
        audio.filename,
        audio.content_type,
    )

    audio_bytes = await audio.read()
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Uploaded audio file is empty.")

    agent = _get_voice_agent()
    try:
        # VoiceAgent.transcribe is synchronous (Groq SDK); run in thread pool
        import asyncio
        text = await asyncio.to_thread(
            agent.transcribe,
            audio_bytes,
            audio.filename or "audio.webm",
        )
    except RuntimeError as exc:
        logger.error("Transcription error: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc))

    return {"text": text}


@router.post("/tts", summary="Convert text to speech (edge-tts)")
async def text_to_speech(request: TTSRequest) -> dict:
    """
    Synthesises *text* into speech using edge-tts and returns base64-encoded MP3.

    Response:
    ```json
    {"audio_base64": "<base64 string>", "voice": "en-US-JennyNeural"}
    ```
    """
    logger.info(
        "TTS request | voice=%s length=%d chars", request.voice, len(request.text)
    )

    agent = _get_voice_agent()
    try:
        audio_base64 = await agent.synthesize(text=request.text, voice=request.voice)
    except RuntimeError as exc:
        logger.error("TTS error: %s", exc)
        raise HTTPException(status_code=502, detail=str(exc))

    return {"audio_base64": audio_base64, "voice": request.voice}
