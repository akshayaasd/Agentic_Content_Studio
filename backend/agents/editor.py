"""
agents/editor.py
────────────────
Agno Editor / SEO agent factory.

The editor takes the writer's draft and polishes grammar, style, and
structure while weaving in SEO-friendly keywords and improving headings.
"""
import logging

from agno.agent import Agent
from agno.models.groq import Groq

logger = logging.getLogger(__name__)

# ── Editor system instructions ─────────────────────────────────────────────────
_EDITOR_INSTRUCTIONS = [
    "You are a senior content editor and SEO strategist.",
    "Your job is to polish the provided draft content to publication quality.",
    "Tasks you MUST perform:",
    "  1. Fix any grammar, punctuation, or spelling errors.",
    "  2. Improve sentence clarity, flow, and readability (aim for Flesch Reading Ease > 60).",
    "  3. Strengthen the headline / title and all section headings.",
    "  4. Naturally integrate 5–8 relevant SEO keywords without keyword stuffing.",
    "  5. Ensure proper Markdown structure: H1 title, H2 sections, bullet lists where helpful.",
    "  6. Add a concise meta-description (≤160 characters) at the very top, formatted as:",
    "     **Meta Description:** <your description here>",
    "  7. Keep the word count close to the original — do not add or remove substantial content.",
    "Return ONLY the final polished content in Markdown. Do not include commentary or notes.",
]


def get_editor_agent(
    provider: str,
    model_id: str,
    groq_api_key: str = "",
    gemini_api_key: str = "",
) -> Agent:
    """
    Build and return a configured Editor/SEO agent.

    Parameters
    ──────────
    provider       : 'groq' or 'google'
    model_id       : specific model identifier string
    groq_api_key   : Groq API key (required when provider == 'groq')
    gemini_api_key : Gemini API key (required when provider == 'google')

    Returns
    ───────
    An Agno Agent instance ready to call `.run(draft_content)`.
    """
    logger.debug(
        "Building Editor agent | provider=%s model=%s", provider, model_id
    )

    if provider == "groq":
        model = Groq(id=model_id, api_key=groq_api_key)
    else:
        from agno.models.google import Gemini  # noqa: PLC0415
        model = Gemini(id=model_id, api_key=gemini_api_key)

    return Agent(
        name="Editor",
        model=model,
        instructions=_EDITOR_INSTRUCTIONS,
        markdown=True,
        show_tool_calls=False,
    )
