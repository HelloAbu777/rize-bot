from unittest.mock import AsyncMock, MagicMock

import pytest

from src.ai.rate_limiter import RateLimiter
from src.database.users import upsert_user
from src.handlers.voice import voice_handler


def _make_voice_update(user_id: int):
    update = MagicMock()
    update.effective_user.id = user_id
    update.effective_user.first_name = "Test"
    update.effective_user.username = "test"
    update.effective_chat.id = user_id
    update.message = MagicMock()
    update.message.reply_text = AsyncMock()
    update.message.chat.send_action = AsyncMock()

    # Voice file mock
    voice = MagicMock()
    voice.mime_type = "audio/ogg"
    voice_file = MagicMock()
    voice_file.download_as_bytearray = AsyncMock(return_value=bytearray(b"fake_audio"))
    voice.get_file = AsyncMock(return_value=voice_file)
    update.message.voice = voice
    return update


def _make_context(db_pool, ai_client, rate_limiter):
    config = MagicMock()
    config.ai_history_limit = 200
    config.ai_conversation_timeout_hours = 24
    context = MagicMock()
    context.bot_data = {
        "db_pool": db_pool,
        "ai_client": ai_client,
        "rate_limiter": rate_limiter,
        "config": config,
    }
    return context


@pytest.mark.asyncio
async def test_voice_handler_saves_transcript_and_replies(db_pool):
    await upsert_user(db_pool, 400, "u", "U", None, "uz")

    ai_client = MagicMock()
    ai_client.chat_with_audio = AsyncMock(return_value=("Salom dunyo", "Salom! Yaxshi savol."))
    rate_limiter = RateLimiter(max_per_minute=10)

    update = _make_voice_update(400)
    context = _make_context(db_pool, ai_client, rate_limiter)

    await voice_handler(update, context)

    # Should reply with combined message
    update.message.reply_text.assert_awaited()
    final_call = update.message.reply_text.await_args_list[-1]
    args, kwargs = final_call
    assert "Salom dunyo" in args[0]
    assert "Salom! Yaxshi savol." in args[0]
    assert "reply_markup" in kwargs

    # DB should have user audio message + model reply
    async with db_pool.acquire() as conn:
        rows = await conn.fetch("SELECT role, content FROM messages ORDER BY id")
        assert len(rows) == 2
        assert rows[0]["role"] == "user"
        assert "[Audio]" in rows[0]["content"]
        assert "Salom dunyo" in rows[0]["content"]
        assert rows[1]["role"] == "model"
        assert rows[1]["content"] == "Salom! Yaxshi savol."


@pytest.mark.asyncio
async def test_voice_handler_blocks_on_rate_limit(db_pool):
    await upsert_user(db_pool, 401, "u", "U", None, "uz")
    ai_client = MagicMock()
    ai_client.chat_with_audio = AsyncMock()
    rate_limiter = RateLimiter(max_per_minute=1)
    rate_limiter.check(401)  # exhaust

    update = _make_voice_update(401)
    context = _make_context(db_pool, ai_client, rate_limiter)

    await voice_handler(update, context)

    ai_client.chat_with_audio.assert_not_awaited()
    update.message.reply_text.assert_awaited_once()
    args, _ = update.message.reply_text.await_args_list[-1]
    assert "tez" in args[0].lower()


@pytest.mark.asyncio
async def test_voice_handler_gemini_error(db_pool):
    from src.ai.client import GeminiError

    await upsert_user(db_pool, 402, "u", "U", None, "uz")
    ai_client = MagicMock()
    ai_client.chat_with_audio = AsyncMock(side_effect=GeminiError("down"))
    rate_limiter = RateLimiter(max_per_minute=10)

    update = _make_voice_update(402)
    context = _make_context(db_pool, ai_client, rate_limiter)

    await voice_handler(update, context)

    update.message.reply_text.assert_awaited()
    args, _ = update.message.reply_text.await_args_list[-1]
    assert "tushunolmadim" in args[0].lower()
