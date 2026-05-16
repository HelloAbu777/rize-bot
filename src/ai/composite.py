"""Composite AI client: tries primary, falls back to secondary on quota errors."""

import logging

from src.ai.client import GeminiError

logger = logging.getLogger(__name__)

QUOTA_HINTS = ("RESOURCE_EXHAUSTED", "429", "quota", "rate limit", "rate_limit")


def _is_quota_error(exc: Exception) -> bool:
    text = str(exc).lower()
    return any(h.lower() in text for h in QUOTA_HINTS)


class CompositeAIClient:
    """Wraps a primary and an optional secondary client.

    For each call, tries primary first. On quota/rate-limit errors falls back
    to secondary. Audio (chat_with_audio) always uses primary because Grok
    doesn't support audio inputs.
    """

    def __init__(self, primary, secondary=None, primary_name: str = "gemini"):
        self._primary = primary
        self._secondary = secondary
        self._primary_name = primary_name

    async def _try_then_fallback(self, method_name: str, *args, **kwargs):
        try:
            return await getattr(self._primary, method_name)(*args, **kwargs)
        except GeminiError as e:
            if self._secondary is None or not _is_quota_error(e):
                raise
            logger.warning(
                "Primary AI (%s) quota error on %s, falling back to secondary: %s",
                self._primary_name,
                method_name,
                e,
            )
            return await getattr(self._secondary, method_name)(*args, **kwargs)

    async def chat(self, history, user_message):
        return await self._try_then_fallback("chat", history, user_message)

    async def chat_with_tools(self, history, user_message, tool_declarations):
        return await self._try_then_fallback(
            "chat_with_tools", history, user_message, tool_declarations
        )

    async def chat_with_tool_result(self, history, user_message, tool_name, tool_args, tool_result):
        return await self._try_then_fallback(
            "chat_with_tool_result", history, user_message, tool_name, tool_args, tool_result
        )

    async def chat_with_audio(self, history, audio_bytes, mime_type):
        # Audio: primary only (Gemini). No fallback.
        return await self._primary.chat_with_audio(history, audio_bytes, mime_type)
