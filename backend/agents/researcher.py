"""
agents/researcher.py
────────────────────
Agno Researcher agent factory.

The researcher uses DuckDuckGo web search to gather facts, statistics, and
context about a given topic before the writer agent drafts the content.
"""
import logging

from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.duckduckgo import DuckDuckGoTools

logger = logging.getLogger(__name__)

# ── System instructions shared by all researcher instances ─────────────────────
_RESEARCHER_INSTRUCTIONS = [
    "Research the given topic thoroughly using web search.",
    "Provide key facts, statistics, recent developments, and relevant context.",
    "Organise your findings with clear headings: Overview, Key Facts, Statistics, Context.",
    "Be concise but comprehensive — aim for structured research notes, not an essay.",
    "Prefer authoritative and recent sources.",
    "Always output valid Markdown.",
]


def get_researcher_agent(
    provider: str,
    model_id: str,
    groq_api_key: str = "",
    gemini_api_key: str = "",
) -> Agent:
    """
    Build and return a configured Researcher agent.

    Parameters
    ──────────
    provider      : 'groq' or 'google'
    model_id      : specific model identifier string
    groq_api_key  : Groq API key (required when provider == 'groq')
    gemini_api_key: Gemini API key (required when provider == 'google')

    Returns
    ───────
    An Agno Agent instance ready to call `.run(topic)`.
    """
    logger.debug("Building Researcher agent | provider=%s model=%s", provider, model_id)

    if provider == "groq":
        model = Groq(id=model_id, api_key=groq_api_key)
    else:
        # Lazy import to avoid startup crash on google-genai version mismatch
        from agno.models.google import Gemini  # noqa: PLC0415
        model = Gemini(id=model_id, api_key=gemini_api_key)

    return Agent(
        name="Researcher",
        model=model,
        tools=[DuckDuckGoTools()],
        instructions=_RESEARCHER_INSTRUCTIONS,
        markdown=True,
        show_tool_calls=False,  # suppress verbose tool-call output in production
    )
