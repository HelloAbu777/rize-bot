"""Grok (xAI) client — OpenAI-compatible. Mirrors GeminiClient interface."""

import json
import logging
from collections.abc import Callable

from openai import AsyncOpenAI, OpenAIError

from src.ai.client import GeminiError as AIClientError  # reuse exception type

logger = logging.getLogger(__name__)


class GrokClient:
    """Async chat completion client backed by xAI's OpenAI-compatible API.

    Supports chat() and chat_with_tools() so it's a drop-in replacement for
    GeminiClient in text-only flows. Audio is NOT supported — voice handler
    keeps using GeminiClient.
    """

    def __init__(
        self,
        api_key: str,
        model: str,
        system_prompt: str | Callable[[], str],
        temperature: float,
        max_output_tokens: int,
        timeout_seconds: int,
        base_url: str = "https://api.x.ai/v1",
    ):
        self._client = AsyncOpenAI(api_key=api_key, base_url=base_url, timeout=timeout_seconds)
        self._model = model
        self._system_prompt = system_prompt
        self._temperature = temperature
        self._max_output_tokens = max_output_tokens

    def _get_system_prompt(self) -> str:
        return self._system_prompt() if callable(self._system_prompt) else self._system_prompt

    def _convert_history(self, history: list[dict]) -> list[dict]:
        """Translate Gemini-style history (role: user|model) to OpenAI messages."""
        out = []
        for msg in history:
            role = "assistant" if msg["role"] == "model" else msg["role"]
            out.append({"role": role, "content": msg["content"]})
        return out

    async def chat(self, history: list[dict], user_message: str) -> str:
        """Plain text chat — returns the assistant's reply text."""
        messages = [{"role": "system", "content": self._get_system_prompt()}]
        messages.extend(self._convert_history(history))
        messages.append({"role": "user", "content": user_message})

        try:
            response = await self._client.chat.completions.create(
                model=self._model,
                messages=messages,
                temperature=self._temperature,
                max_tokens=self._max_output_tokens,
            )
        except OpenAIError as e:
            logger.warning("Grok API call failed: %s", e)
            raise AIClientError(str(e)) from e

        choice = response.choices[0]
        return choice.message.content or ""

    async def chat_with_tools(
        self,
        history: list[dict],
        user_message: str,
        tool_declarations: list[dict],
    ) -> dict:
        """One round of chat with tools. Returns:
        {"type": "text", "text": "..."}  — direct answer
        {"type": "function_call", "name": "...", "args": {...}}  — wants tool
        """
        messages = [{"role": "system", "content": self._get_system_prompt()}]
        messages.extend(self._convert_history(history))
        messages.append({"role": "user", "content": user_message})

        tools = [
            {
                "type": "function",
                "function": {
                    "name": decl["name"],
                    "description": decl["description"],
                    "parameters": decl["parameters"],
                },
            }
            for decl in tool_declarations
        ] or None

        try:
            response = await self._client.chat.completions.create(
                model=self._model,
                messages=messages,
                temperature=self._temperature,
                max_tokens=self._max_output_tokens,
                tools=tools,
            )
        except OpenAIError as e:
            logger.warning("Grok tools call failed: %s", e)
            raise AIClientError(str(e)) from e

        msg = response.choices[0].message
        if msg.tool_calls:
            call = msg.tool_calls[0]
            try:
                args = json.loads(call.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {}
            return {"type": "function_call", "name": call.function.name, "args": args}
        return {"type": "text", "text": msg.content or ""}

    async def chat_with_tool_result(
        self,
        history: list[dict],
        user_message: str,
        tool_name: str,
        tool_args: dict,
        tool_result: dict,
    ) -> str:
        """Continue the conversation after a tool call to get the final text reply."""
        messages = [{"role": "system", "content": self._get_system_prompt()}]
        messages.extend(self._convert_history(history))
        messages.append({"role": "user", "content": user_message})
        # The assistant's prior turn that requested the tool call.
        # We synthesise a tool_call_id for protocol compliance.
        tool_call_id = f"call_{tool_name}"
        messages.append(
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": tool_call_id,
                        "type": "function",
                        "function": {
                            "name": tool_name,
                            "arguments": json.dumps(tool_args),
                        },
                    }
                ],
            }
        )
        messages.append(
            {
                "role": "tool",
                "tool_call_id": tool_call_id,
                "content": json.dumps(tool_result),
            }
        )

        try:
            response = await self._client.chat.completions.create(
                model=self._model,
                messages=messages,
                temperature=self._temperature,
                max_tokens=self._max_output_tokens,
            )
        except OpenAIError as e:
            logger.warning("Grok tool-result call failed: %s", e)
            raise AIClientError(str(e)) from e

        return response.choices[0].message.content or ""
