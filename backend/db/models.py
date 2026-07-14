"""
db/models.py
────────────
SQLAlchemy ORM models for Agentic Content Studio.
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text

from .database import Base


class ContentHistory(Base):
    """
    Stores every completed content-generation run for a session.

    Fields
    ──────
    id              : UUID primary key (string representation)
    session_id      : client-provided session identifier (used to group history)
    tool_type       : generation mode — 'article' | 'blog' | 'rewrite' | 'paragraph'
    model_provider  : LLM provider used — 'groq' | 'google'
    model_id        : specific model identifier (e.g. 'llama-3.3-70b-versatile')
    topic           : the original user prompt / topic
    content         : the final edited content (markdown)
    image_url       : URL or base64 data-URI of the generated image (nullable)
    audio_base64    : base64-encoded TTS audio MP3 (nullable, populated on demand)
    created_at      : UTC timestamp of creation
    """

    __tablename__ = "content_history"

    id: str = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
        index=True,
    )
    session_id: str = Column(String(36), nullable=False, index=True)
    tool_type: str = Column(String(32), nullable=False)
    model_provider: str = Column(String(32), nullable=False)
    model_id: str = Column(String(64), nullable=False)
    topic: str = Column(Text, nullable=False)
    content: str = Column(Text, nullable=False)
    image_url: str = Column(Text, nullable=True)
    audio_base64: str = Column(Text, nullable=True)
    created_at: datetime = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    def to_dict(self) -> dict:
        """Serialise the model to a plain dict suitable for JSON responses."""
        return {
            "id": self.id,
            "session_id": self.session_id,
            "tool_type": self.tool_type,
            "model_provider": self.model_provider,
            "model_id": self.model_id,
            "topic": self.topic,
            "content": self.content,
            "image_url": self.image_url,
            "audio_base64": self.audio_base64,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
