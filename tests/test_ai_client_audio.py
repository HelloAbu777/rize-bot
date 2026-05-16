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


def _mock_genai(response_text: str):
    """Helper to mock genai.Client returning the given response text."""
    mock_response = MagicMock()
    mock_response.text = response_text
    mock_models = MagicMock()
    mock_models.generate_content = AsyncMock(return_value=mock_response)
    mock_instance = MagicMock()
    mock_instance.aio.models = mock_models
    return mock_instance, mock_models


@pytest.mark.asyncio
async def test_chat_with_audio_parses_transcript_and_reply():
    instance, models = _mock_genai(
        "TRANSKRIPSIYA: Salom, qalaysan\n\nJAVOB: Yaxshi, rahmat! Sizga qanday yordam?"
    )
    with patch("src.ai.client.genai.Client", return_value=instance):
        client = _build_client()
        transcript, reply = await client.chat_with_audio(
            history=[],
            audio_bytes=b"fake_ogg_bytes",
            mime_type="audio/ogg",
        )
        assert transcript == "Salom, qalaysan"
        assert reply == "Yaxshi, rahmat! Sizga qanday yordam?"


@pytest.mark.asyncio
async def test_chat_with_audio_sends_inline_audio_part():
    instance, models = _mock_genai("TRANSKRIPSIYA: x\n\nJAVOB: y")
    with patch("src.ai.client.genai.Client", return_value=instance):
        client = _build_client()
        await client.chat_with_audio(
            history=[{"role": "user", "content": "oldingi"}],
            audio_bytes=b"abc",
            mime_type="audio/ogg",
        )
        kwargs = models.generate_content.await_args.kwargs
        contents = kwargs["contents"]
        # history + the new audio entry
        assert len(contents) == 2
        last_parts = contents[-1]["parts"]
        # Should contain inline_data with audio
        assert any("inline_data" in p for p in last_parts)
        inline = next(p for p in last_parts if "inline_data" in p)
        assert inline["inline_data"]["mime_type"] == "audio/ogg"
        assert inline["inline_data"]["data"] == b"abc"


@pytest.mark.asyncio
async def test_chat_with_audio_fallback_when_no_marker():
    """If Gemini doesn't follow the TRANSKRIPSIYA/JAVOB format, return whole text as reply."""
    instance, _ = _mock_genai("Faqat oddiy javob keldi.")
    with patch("src.ai.client.genai.Client", return_value=instance):
        client = _build_client()
        transcript, reply = await client.chat_with_audio(
            history=[], audio_bytes=b"x", mime_type="audio/ogg"
        )
        assert transcript == ""
        assert reply == "Faqat oddiy javob keldi."


@pytest.mark.asyncio
async def test_chat_with_audio_wraps_api_error():
    mock_models = MagicMock()
    mock_models.generate_content = AsyncMock(side_effect=RuntimeError("down"))
    instance = MagicMock()
    instance.aio.models = mock_models
    with patch("src.ai.client.genai.Client", return_value=instance):
        client = _build_client()
        with pytest.raises(GeminiError):
            await client.chat_with_audio(history=[], audio_bytes=b"x", mime_type="audio/ogg")
