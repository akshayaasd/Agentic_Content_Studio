"""
agents/team.py
──────────────
ContentTeam: orchestrates Researcher → Writer → Editor sequentially,
then generates an image via HuggingFace SDXL.

Yields SSE-compatible dicts at each stage so the route layer can stream
progress to the browser in real time.
"""
import asyncio
import base64
import logging
from typing import AsyncGenerator, Optional

import httpx

from .editor import get_editor_agent
from .researcher import get_researcher_agent
from .writer import get_writer_agent

logger = logging.getLogger(__name__)

# ── HuggingFace SDXL config ───────────────────────────────────────────────────
_HF_IMAGE_URL = (
    "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0"
)
_HF_TIMEOUT = 120  # SDXL cold-start can be slow on free tier


class ContentTeam:
    """
    Multi-agent pipeline: Researcher → Writer → Editor → Image Generation.

    Usage
    ─────
    team = ContentTeam(provider, model_id, groq_key, gemini_key, hf_key)
    async for event in team.run(topic, tool_type):
        # each event is a dict with at least {"stage": str}
        send_sse(event)
    """

    def __init__(
        self,
        provider: str,
        model_id: str,
        groq_key: str,
        gemini_key: str,
        hf_key: str,
    ) -> None:
        self.provider = provider
        self.model_id = model_id
        self.groq_key = groq_key
        self.gemini_key = gemini_key
        self.hf_key = hf_key

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _run_agent_sync(self, agent, prompt: str) -> str:
        """
        Run an Agno agent synchronously and return the response content string.
        Agno's .run() is blocking — this is always called inside asyncio.to_thread().
        """
        response = agent.run(prompt)
        # Agno returns a RunResponse; the text content lives in .content
        if hasattr(response, "content") and response.content:
            return str(response.content)
        # Fallback: some versions return a string directly
        return str(response)

    async def _run_agent(self, agent, prompt: str) -> str:
        """Async wrapper: offloads the blocking agent call to a thread pool."""
        return await asyncio.to_thread(self._run_agent_sync, agent, prompt)

    async def _generate_image(self, topic: str) -> Optional[str]:
        """
        Call HuggingFace SDXL inference API and return a base64-encoded PNG.
        Returns None on any error (image generation is best-effort).
        """
        if not self.hf_key:
            logger.warning("HF_API_KEY not set — skipping image generation.")
            return None

        prompt_text = (
            f"High-quality digital illustration for an article about: {topic}. "
            "Professional, clean, modern style, vibrant colours."
        )
        headers = {"Authorization": f"Bearer {self.hf_key}"}
        payload = {
            "inputs": prompt_text,
            "parameters": {"num_inference_steps": 25, "guidance_scale": 7.5},
        }

        try:
            async with httpx.AsyncClient(timeout=_HF_TIMEOUT) as client:
                resp = await client.post(_HF_IMAGE_URL, headers=headers, json=payload)
                resp.raise_for_status()
                image_bytes = resp.content
                encoded = base64.b64encode(image_bytes).decode("utf-8")
                logger.info("Image generated successfully (%d bytes)", len(image_bytes))
                return encoded
        except httpx.HTTPStatusError as exc:
            # 503 = model loading; 429 = rate limit — both are transient
            logger.warning(
                "HF image API returned HTTP %s: %s",
                exc.response.status_code,
                exc.response.text[:200],
            )
            return None
        except Exception as exc:
            logger.error("HF image generation failed: %s", exc, exc_info=True)
            return None

    # ── Public streaming entry point ──────────────────────────────────────────

    async def run(
        self, topic: str, tool_type: str
    ) -> AsyncGenerator[dict, None]:
        """
        Execute the full pipeline and yield SSE-ready event dicts.

        Event schema
        ─────────────
        Intermediate stages:
          {"stage": "researching" | "writing" | "editing" | "image", "message": str}

        After each agent completes, an additional event carrying its output:
          {"stage": "research_done", "content": str}
          {"stage": "draft_done",    "content": str}
          {"stage": "edit_done",     "content": str}

        Final event:
          {
            "stage":        "done",
            "content":      str,          # final edited content
            "research":     str,          # raw research notes
            "image_base64": "Optional[str]",  # base64 PNG or None
          }

        On error:
          {"stage": "error", "message": str}
        """
        research_notes: str = ""
        draft: str = ""
        final_content: str = ""
        image_base64: Optional[str] = None

        # ── Stage 1: Research ─────────────────────────────────────────────────
        try:
            yield {"stage": "researching", "message": "🔍 Gathering facts and data…"}

            researcher = get_researcher_agent(
                provider=self.provider,
                model_id=self.model_id,
                groq_api_key=self.groq_key,
                gemini_api_key=self.gemini_key,
            )
            research_notes = await self._run_agent(
                researcher,
                f"Research this topic thoroughly: {topic}",
            )
            logger.info("Research complete (%d chars)", len(research_notes))
            yield {"stage": "research_done", "content": research_notes}

        except Exception as exc:
            logger.error("Research stage failed: %s", exc, exc_info=True)
            yield {"stage": "error", "message": f"Research failed: {exc}"}
            return

        # ── Stage 2: Writing ──────────────────────────────────────────────────
        try:
            yield {"stage": "writing", "message": "✍️ Drafting content…"}

            writer = get_writer_agent(
                provider=self.provider,
                model_id=self.model_id,
                tool_type=tool_type,
                groq_api_key=self.groq_key,
                gemini_api_key=self.gemini_key,
            )
            writer_prompt = (
                f"Topic: {topic}\n\n"
                f"Research Notes:\n{research_notes}\n\n"
                f"Write a {tool_type} based on the above research."
            )
            draft = await self._run_agent(writer, writer_prompt)
            logger.info("Draft complete (%d chars)", len(draft))
            yield {"stage": "draft_done", "content": draft}

        except Exception as exc:
            logger.error("Writing stage failed: %s", exc, exc_info=True)
            yield {"stage": "error", "message": f"Writing failed: {exc}"}
            return

        # ── Stage 3: Editing ──────────────────────────────────────────────────
        try:
            yield {"stage": "editing", "message": "🧹 Polishing and optimising for SEO…"}

            editor = get_editor_agent(
                provider=self.provider,
                model_id=self.model_id,
                groq_api_key=self.groq_key,
                gemini_api_key=self.gemini_key,
            )
            editor_prompt = (
                f"Topic: {topic}\n\n"
                f"Draft Content:\n{draft}\n\n"
                "Please polish this draft and optimise it for SEO."
            )
            final_content = await self._run_agent(editor, editor_prompt)
            logger.info("Editing complete (%d chars)", len(final_content))
            yield {"stage": "edit_done", "content": final_content}

        except Exception as exc:
            logger.error("Editing stage failed: %s", exc, exc_info=True)
            # Fall back to the unedited draft rather than aborting entirely
            final_content = draft
            yield {
                "stage": "edit_done",
                "content": final_content,
                "warning": f"Editor failed ({exc}); using unedited draft.",
            }

        # ── Stage 4: Image generation ─────────────────────────────────────────
        yield {"stage": "image", "message": "🎨 Generating illustration…"}
        image_base64 = await self._generate_image(topic)

        # ── Final event ───────────────────────────────────────────────────────
        yield {
            "stage": "done",
            "content": final_content,
            "research": research_notes,
            "image_base64": image_base64,
        }
        logger.info("ContentTeam pipeline complete for topic: %s", topic)
