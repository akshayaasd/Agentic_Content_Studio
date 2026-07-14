"""
agents/writer.py
────────────────
Agno Writer agent factory.

Produces a different system persona and instructions depending on the
requested *tool_type* (article, blog, rewrite, paragraph).
"""
import logging

from agno.agent import Agent
from agno.models.groq import Groq

logger = logging.getLogger(__name__)

# ── Per-tool-type instructions ─────────────────────────────────────────────────
_INSTRUCTIONS: dict[str, list[str]] = {
    "article": [
        "You are an expert journalist and long-form content writer.",
        "Write a well-structured, in-depth article using the provided research notes.",
        "Include an engaging introduction, clearly delineated sections with H2/H3 headings, "
        "supporting evidence, and a conclusion.",
        "Aim for 600–1000 words. Use active voice and authoritative tone.",
        "Format in Markdown.",
    ],
    "blog": [
        "You are a popular tech and lifestyle blogger with a conversational, engaging style.",
        "Write an approachable blog post based on the provided research notes.",
        "Start with a compelling hook, use short paragraphs, include bullet lists for "
        "scannable content, and end with a call-to-action or thought-provoking question.",
        "Aim for 400–700 words. Use a friendly, relatable tone.",
        "Format in Markdown.",
    ],
    "rewrite": [
        "You are a professional copy editor specialising in content transformation.",
        "Rewrite the provided text to make it clearer, more engaging, and better structured.",
        "Preserve all factual information. Improve flow, vocabulary, and readability.",
        "Do NOT add new facts — only improve what is already there.",
        "Format the output in Markdown.",
    ],
    "paragraph": [
        "You are a concise and precise content writer.",
        "Write a single, well-crafted paragraph (5–8 sentences) on the given topic.",
        "Use the provided research for accuracy. Be informative yet succinct.",
        "No headings — just a single cohesive paragraph.",
        "Plain text output (no Markdown needed).",
    ],
}

# Fallback for unknown tool types
_DEFAULT_INSTRUCTIONS = [
    "You are a skilled content writer.",
    "Write clear, accurate, and engaging content based on the provided research notes.",
    "Format in Markdown.",
]


def get_writer_agent(
    provider: str,
    model_id: str,
    tool_type: str,
    groq_api_key: str = "",
    gemini_api_key: str = "",
) -> Agent:
    """
    Build and return a configured Writer agent tailored to the given tool_type.

    Parameters
    ──────────
    provider       : 'groq' or 'google'
    model_id       : specific model identifier string
    tool_type      : 'article' | 'blog' | 'rewrite' | 'paragraph'
    groq_api_key   : Groq API key (required when provider == 'groq')
    gemini_api_key : Gemini API key (required when provider == 'google')

    Returns
    ───────
    An Agno Agent instance ready to call `.run(prompt)`.
    """
    logger.debug(
        "Building Writer agent | provider=%s model=%s tool_type=%s",
        provider,
        model_id,
        tool_type,
    )

    instructions = _INSTRUCTIONS.get(tool_type, _DEFAULT_INSTRUCTIONS)

    if provider == "groq":
        model = Groq(id=model_id, api_key=groq_api_key)
    else:
        from agno.models.google import Gemini  # noqa: PLC0415
        model = Gemini(id=model_id, api_key=gemini_api_key)

    return Agent(
        name="Writer",
        model=model,
        instructions=instructions,
        markdown=(tool_type != "paragraph"),
        show_tool_calls=False,
    )
