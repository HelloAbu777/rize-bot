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

    def _get_system_prompt(self) -> str:
        """Return the system prompt; supports str or zero-arg callable."""
        return self._system_prompt() if callable(self._system_prompt) else self._system_prompt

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
                    system_instruction=self._get_system_prompt(),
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
                    system_instruction=self._get_system_prompt(),
                    temperature=self._temperature,
                    max_output_tokens=self._max_output_tokens,
                ),
            )
        except Exception as e:
            logger.warning("Gemini audio call failed: %s", e)
            raise GeminiError(str(e)) from e

        text = response.text or ""
        return _parse_audio_response(text)

    async def chat_with_tools(
        self,
        history: list[dict],
        user_message: str,
        tool_declarations: list[dict],
    ) -> dict:
        """One round of chat with tools available. Returns dict with either:
        {"type": "text", "text": "..."}  — model answered directly
        {"type": "function_call", "name": "...", "args": {...}}  — model wants to call tool
        """
        contents = [{"role": msg["role"], "parts": [{"text": msg["content"]}]} for msg in history]
        contents.append({"role": "user", "parts": [{"text": user_message}]})

        tools_param = [{"function_declarations": tool_declarations}] if tool_declarations else None

        try:
            response = await self._client.aio.models.generate_content(
                model=self._model,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=self._get_system_prompt(),
                    temperature=self._temperature,
                    max_output_tokens=self._max_output_tokens,
                    tools=tools_param,
                ),
            )
        except Exception as e:
            logger.warning("Gemini tools call failed: %s", e)
            raise GeminiError(str(e)) from e

        return _extract_first_part(response)

    async def chat_with_tool_result(
        self,
        history: list[dict],
        user_message: str,
        tool_name: str,
        tool_args: dict,
        tool_result: dict,
    ) -> str:
        """Send back a tool result after a function_call and get the final text response."""
        contents = [{"role": msg["role"], "parts": [{"text": msg["content"]}]} for msg in history]
        contents.append({"role": "user", "parts": [{"text": user_message}]})
        contents.append(
            {
                "role": "model",
                "parts": [{"function_call": {"name": tool_name, "args": tool_args}}],
            }
        )
        contents.append(
            {
                "role": "user",
                "parts": [{"function_response": {"name": tool_name, "response": tool_result}}],
            }
        )

        try:
            response = await self._client.aio.models.generate_content(
                model=self._model,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=self._get_system_prompt(),
                    temperature=self._temperature,
                    max_output_tokens=self._max_output_tokens,
                ),
            )
        except Exception as e:
            logger.warning("Gemini tool-result call failed: %s", e)
            raise GeminiError(str(e)) from e

        return response.text or ""


def _extract_first_part(response) -> dict:
    """Extract either a text or function_call from the first candidate's first part."""
    try:
        candidates = response.candidates or []
        if not candidates:
            return {"type": "text", "text": response.text or ""}
        parts = candidates[0].content.parts or []
        for part in parts:
            fn = getattr(part, "function_call", None)
            if fn is not None and fn.name:
                args = dict(fn.args) if fn.args else {}
                return {"type": "function_call", "name": fn.name, "args": args}
        return {"type": "text", "text": response.text or ""}
    except Exception:
        return {"type": "text", "text": response.text or ""}


def _parse_audio_response(text: str) -> tuple[str, str]:
    """Parse 'TRANSKRIPSIYA: ...\\n\\nJAVOB: ...' format."""
    if "TRANSKRIPSIYA:" not in text or "JAVOB:" not in text:
        return "", text.strip()
    transcript_part, _, rest = text.partition("JAVOB:")
    transcript = transcript_part.replace("TRANSKRIPSIYA:", "").strip()
    reply = rest.strip()
    return transcript, reply
