import logging

from google import genai
from google.genai import types

logger = logging.getLogger(__name__)


class GeminiError(Exception):
    """Wraps any error from the Gemini API."""


class GeminiClient:
    """Async wrapper around google-genai for chat completions."""

    def __init__(
        self,
        api_key: str,
        model: str,
        system_prompt: str,
        temperature: float,
        max_output_tokens: int,
        timeout_seconds: int,
    ):
        self._client = genai.Client(api_key=api_key)
        self._model = model
        self._system_prompt = system_prompt
        self._temperature = temperature
        self._max_output_tokens = max_output_tokens
        self._timeout_seconds = timeout_seconds

    async def chat(self, history: list[dict], user_message: str) -> str:
        """Send a chat request to Gemini.

        history: list of {"role": "user"|"model", "content": str}
        user_message: the new user message to append
        Returns the model's text response, or empty string if none.
        Raises GeminiError on any failure.
        """
        contents = [{"role": msg["role"], "parts": [{"text": msg["content"]}]} for msg in history]
        contents.append({"role": "user", "parts": [{"text": user_message}]})

        try:
            response = await self._client.aio.models.generate_content(
                model=self._model,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=self._system_prompt,
                    temperature=self._temperature,
                    max_output_tokens=self._max_output_tokens,
                ),
            )
        except Exception as e:
            logger.warning("Gemini API call failed: %s", e)
            raise GeminiError(str(e)) from e

        return response.text or ""

    async def chat_with_audio(
        self,
        history: list[dict],
        audio_bytes: bytes,
        mime_type: str,
    ) -> tuple[str, str]:
        """Send audio + history to Gemini. Returns (transcript, reply).

        Asks Gemini to format response as:
            TRANSKRIPSIYA: <user's words>

            JAVOB: <AI reply>

        If the format isn't matched, transcript is empty and the full text is the reply.
        """
        contents = [{"role": msg["role"], "parts": [{"text": msg["content"]}]} for msg in history]
        contents.append(
            {
                "role": "user",
                "parts": [
                    {"inline_data": {"mime_type": mime_type, "data": audio_bytes}},
                    {
                        "text": (
                            "Ovoz xabarini transkripsiya qil va keyin javob ber. "
                            "Javobingni shu formatda qaytar:\n\n"
                            "TRANSKRIPSIYA: <ovoz yozuvi>\n\n"
                            "JAVOB: <sizning odatiy javobingiz>"
                        )
                    },
                ],
            }
        )

        try:
            response = await self._client.aio.models.generate_content(
                model=self._model,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=self._system_prompt,
                    temperature=self._temperature,
                    max_output_tokens=self._max_output_tokens,
                ),
            )
        except Exception as e:
            logger.warning("Gemini audio call failed: %s", e)
            raise GeminiError(str(e)) from e

        text = response.text or ""
        return _parse_audio_response(text)


def _parse_audio_response(text: str) -> tuple[str, str]:
    """Parse 'TRANSKRIPSIYA: ...\\n\\nJAVOB: ...' format."""
    if "TRANSKRIPSIYA:" not in text or "JAVOB:" not in text:
        return "", text.strip()
    transcript_part, _, rest = text.partition("JAVOB:")
    transcript = transcript_part.replace("TRANSKRIPSIYA:", "").strip()
    reply = rest.strip()
    return transcript, reply
