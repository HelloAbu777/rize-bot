from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.ai.client import GeminiClient, GeminiError


def _build_client():
    return GeminiClient(
        api_key="key",
        model="gemini-2.5-flash",
        system_prompt="You are R.I.Z.E",
        temperature=0.7,
        max_output_tokens=2048,
        timeout_seconds=30,
    )


@pytest.mark.asyncio
async def test_chat_formats_history_and_calls_api():
    mock_response = MagicMock()
    mock_response.text = "Salom!"

    with patch("src.ai.client.genai.Client") as MockClient:
        mock_models = MagicMock()
        mock_models.generate_content = AsyncMock(return_value=mock_response)
        mock_instance = MagicMock()
        mock_instance.aio.models = mock_models
        MockClient.return_value = mock_instance

        client = _build_client()
        history = [
            {"role": "user", "content": "Salom"},
            {"role": "model", "content": "Assalomu alaykum"},
        ]
        result = await client.chat(history, "Yangi savol")

        assert result == "Salom!"
        mock_models.generate_content.assert_awaited_once()
        call_kwargs = mock_models.generate_content.await_args.kwargs
        contents = call_kwargs["contents"]
        assert len(contents) == 3
        assert contents[0] == {"role": "user", "parts": [{"text": "Salom"}]}
        assert contents[1] == {"role": "model", "parts": [{"text": "Assalomu alaykum"}]}
        assert contents[2] == {"role": "user", "parts": [{"text": "Yangi savol"}]}


@pytest.mark.asyncio
async def test_chat_wraps_api_error():
    with patch("src.ai.client.genai.Client") as MockClient:
        mock_models = MagicMock()
        mock_models.generate_content = AsyncMock(side_effect=RuntimeError("API down"))
        mock_instance = MagicMock()
        mock_instance.aio.models = mock_models
        MockClient.return_value = mock_instance

        client = _build_client()
        with pytest.raises(GeminiError):
            await client.chat([], "hi")


@pytest.mark.asyncio
async def test_chat_returns_empty_string_when_no_text():
    mock_response = MagicMock()
    mock_response.text = None

    with patch("src.ai.client.genai.Client") as MockClient:
        mock_models = MagicMock()
        mock_models.generate_content = AsyncMock(return_value=mock_response)
        mock_instance = MagicMock()
        mock_instance.aio.models = mock_models
        MockClient.return_value = mock_instance

        client = _build_client()
        result = await client.chat([], "hi")
        assert result == ""
