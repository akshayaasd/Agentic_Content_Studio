"""
agents/voice_agent.py
──────────────────────
VoiceAgent: wraps Groq Whisper (ASR) and edge-tts (TTS).

  - transcribe()  : audio bytes  →  plain text  (via Groq whisper-large-v3)
  - synthesize()  : plain text   →  base64 MP3  (via edge-tts, no API cost)
"""
import asyncio
import base64
import io
import logging
import tempfile
import os

import edge_tts
from groq import Groq as GroqClient

logger = logging.getLogger(__name__)

# Groq's free Whisper model
_WHISPER_MODEL = "whisper-large-v3"

# Default TTS voice (Microsoft Neural, free via edge-tts)
DEFAULT_VOICE = "en-US-JennyNeural"


class VoiceAgent:
    """Handles speech-to-text (ASR) and text-to-speech (TTS) operations."""

    def __init__(self, groq_api_key: str) -> None:
        """
        Parameters
        ──────────
        groq_api_key : Groq API key used to authenticate Whisper ASR calls.
        """
        self._client = GroqClient(api_key=groq_api_key)

    # ── ASR ───────────────────────────────────────────────────────────────────

    def transcribe(self, audio_bytes: bytes, filename: str = "audio.webm") -> str:
        """
        Transcribe *audio_bytes* using Groq's hosted Whisper model.

        Parameters
        ──────────
        audio_bytes : raw audio bytes (webm, mp3, wav, ogg, etc.)
        filename    : filename hint passed to the API (affects format detection)

        Returns
        ───────
        Transcribed text string.

        Raises
        ──────
        RuntimeError if the Groq API call fails.
        """
        logger.info("Transcribing audio (%d bytes, file=%s)", len(audio_bytes), filename)
        try:
            # Groq SDK expects a file-like tuple: (filename, file_object, content_type)
            audio_file = (filename, io.BytesIO(audio_bytes), "audio/webm")
            response = self._client.audio.transcriptions.create(
                model=_WHISPER_MODEL,
                file=audio_file,
                response_format="text",
            )
            # response is a plain string when response_format="text"
            text = response if isinstance(response, str) else response.text
            logger.info("Transcription complete: %d characters", len(text))
            return text.strip()
        except Exception as exc:
            logger.error("Whisper transcription failed: %s", exc, exc_info=True)
            raise RuntimeError(f"Transcription failed: {exc}") from exc

    # ── TTS ───────────────────────────────────────────────────────────────────

    async def synthesize(
        self, text: str, voice: str = DEFAULT_VOICE
    ) -> str:
        """
        Convert *text* to speech using edge-tts and return a base64-encoded MP3.

        edge-tts streams audio from Microsoft's TTS service at no cost.

        Parameters
        ──────────
        text  : plain text to synthesise (Markdown stripped by caller if needed)
        voice : edge-tts voice name (see `edge-tts --list-voices`)

        Returns
        ───────
        Base64-encoded string of the MP3 audio bytes.

        Raises
        ──────
        RuntimeError if synthesis fails.
        """
        logger.info("Synthesising TTS | voice=%s length=%d chars", voice, len(text))
        try:
            # edge-tts writes to a file; we use a temp file then read it back.
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
                tmp_path = tmp.name

            communicate = edge_tts.Communicate(text=text, voice=voice)
            await communicate.save(tmp_path)

            with open(tmp_path, "rb") as f:
                audio_bytes = f.read()

            os.unlink(tmp_path)  # clean up temp file

            encoded = base64.b64encode(audio_bytes).decode("utf-8")
            logger.info("TTS synthesis complete: %d bytes → base64", len(audio_bytes))
            return encoded

        except Exception as exc:
            logger.error("edge-tts synthesis failed: %s", exc, exc_info=True)
            raise RuntimeError(f"TTS synthesis failed: {exc}") from exc
