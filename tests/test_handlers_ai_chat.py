from unittest.mock import AsyncMock, MagicMock

import pytest

from src.ai.rate_limiter import RateLimiter
from src.database.users import upsert_user
from src.handlers.ai_chat import ai_chat_handler


def _make_update(user_id: int, text: str):
    update = MagicMock()
    update.effective_user.id = user_id
    update.effective_user.first_name = "Test"
    update.effective_user.username = "test"
    update.effective_chat.id = user_id
    update.message = MagicMock()
    update.message.text = text
    update.message.reply_text = AsyncMock()
    update.message.chat.send_action = AsyncMock()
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
async def test_ai_chat_creates_conversation_and_saves_messages(db_pool):
    await upsert_user(db_pool, 200, "u", "U", None, "uz")

    ai_client = MagicMock()
    ai_client.chat = AsyncMock(return_value="AI javobi")
    rate_limiter = RateLimiter(max_per_minute=10)

    update = _make_update(200, "Salom")
    context = _make_context(db_pool, ai_client, rate_limiter)

    await ai_chat_handler(update, context)

    update.message.reply_text.assert_awaited_once()
    args, kwargs = update.message.reply_text.call_args
    assert args[0] == "AI javobi"
    assert "reply_markup" in kwargs

    ai_client.chat.assert_awaited_once()
    chat_args = ai_client.chat.await_args.args
    assert chat_args[0] == []
    assert chat_args[1] == "Salom"

    async with db_pool.acquire() as conn:
        msgs = await conn.fetch("SELECT role, content FROM messages ORDER BY id")
        assert len(msgs) == 2
        assert msgs[0]["role"] == "user"
        assert msgs[0]["content"] == "Salom"
        assert msgs[1]["role"] == "model"
        assert msgs[1]["content"] == "AI javobi"


@pytest.mark.asyncio
async def test_ai_chat_passes_history(db_pool):
    await upsert_user(db_pool, 201, "u", "U", None, "uz")
    rate_limiter = RateLimiter(max_per_minute=10)

    # First exchange
    ai_client_1 = MagicMock()
    ai_client_1.chat = AsyncMock(return_value="Salom!")
    update1 = _make_update(201, "Salom")
    context = _make_context(db_pool, ai_client_1, rate_limiter)
    await ai_chat_handler(update1, context)

    # Second message — history should include first exchange
    ai_client_2 = MagicMock()
    ai_client_2.chat = AsyncMock(return_value="Javob 2")
    update2 = _make_update(201, "Yana savol")
    context.bot_data["ai_client"] = ai_client_2
    await ai_chat_handler(update2, context)

    chat_args = ai_client_2.chat.await_args.args
    history = chat_args[0]
    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[0]["content"] == "Salom"
    assert history[1]["role"] == "model"
    assert history[1]["content"] == "Salom!"
    assert chat_args[1] == "Yana savol"


@pytest.mark.asyncio
async def test_ai_chat_blocks_when_rate_limited(db_pool):
    await upsert_user(db_pool, 202, "u", "U", None, "uz")

    ai_client = MagicMock()
    ai_client.chat = AsyncMock(return_value="should not be called")
    rate_limiter = RateLimiter(max_per_minute=1)
    rate_limiter.check(202)  # exhaust

    update = _make_update(202, "Salom")
    context = _make_context(db_pool, ai_client, rate_limiter)

    await ai_chat_handler(update, context)

    ai_client.chat.assert_not_awaited()
    update.message.reply_text.assert_awaited_once()
    args, _ = update.message.reply_text.call_args
    assert "tez" in args[0].lower()


@pytest.mark.asyncio
async def test_ai_chat_handles_gemini_error(db_pool):
    from src.ai.client import GeminiError

    await upsert_user(db_pool, 203, "u", "U", None, "uz")

    ai_client = MagicMock()
    ai_client.chat = AsyncMock(side_effect=GeminiError("API down"))
    rate_limiter = RateLimiter(max_per_minute=10)

    update = _make_update(203, "Salom")
    context = _make_context(db_pool, ai_client, rate_limiter)

    await ai_chat_handler(update, context)

    update.message.reply_text.assert_awaited_once()
    args, _ = update.message.reply_text.call_args
    assert "mavjud emas" in args[0].lower()
