"""
config.py
─────────
Centralised settings loaded from environment variables / .env file.
Uses pydantic-settings for validation and type coercion.
"""
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application-wide settings resolved from environment variables."""

    # ── LLM Providers ──────────────────────────────────────────────────────────
    GROQ_API_KEY: str = Field(default="", description="Groq API key")
    GEMINI_API_KEY: str = Field(default="", description="Google Gemini API key")

    # ── Image Generation ───────────────────────────────────────────────────────
    HF_API_KEY: str = Field(default="", description="HuggingFace Inference API key")

    # ── Persistence ────────────────────────────────────────────────────────────
    DATABASE_URL: str = Field(
        default="sqlite+aiosqlite:///./studio.db",
        description="Async SQLAlchemy connection string",
    )

    # ── In-Memory Cache ────────────────────────────────────────────────────────
    CACHE_TTL_SECONDS: int = Field(
        default=300, description="Default TTL for in-memory cache entries (seconds)"
    )

    class Config:
        env_file = ".env"          # load from .env in the working directory
        env_file_encoding = "utf-8"
        case_sensitive = True      # env vars are UPPER_CASE by convention


# Single shared instance — import this everywhere.
settings = Settings()
