from unittest.mock import AsyncMock, MagicMock

import pytest

from src.database.conversations import get_or_create_active
from src.database.users import upsert_user
from src.handlers.clear import (
    clear_no_handler,
    clear_text_handler,
    clear_yes_handler,
)


def _make_text_update(user_id: int):
    update = MagicMock()
    update.effective_user.id = user_id
    update.message = MagicMock()
    update.message.reply_text = AsyncMock()
    return update


def _make_callback_update(user_id: int, data: str):
    update = MagicMock()
    update.effective_user.id = user_id
    update.callback_query = MagicMock()
    update.callback_query.data = data
    update.callback_query.answer = AsyncMock()
    update.callback_query.edit_message_text = AsyncMock()
    return update


@pytest.mark.asyncio
async def test_clear_text_handler_shows_inline_confirm():
    update = _make_text_update(300)
    context = MagicMock()
    await clear_text_handler(update, context)

    update.message.reply_text.assert_awaited_once()
    args, kwargs = update.message.reply_text.call_args
    assert "aminmisiz" in args[0].lower()
    assert "reply_markup" in kwargs


@pytest.mark.asyncio
async def test_clear_yes_closes_conversation(db_pool):
    await upsert_user(db_pool, 301, "u", "U", None, "uz")
    conv = await get_or_create_active(db_pool, 301, timeout_hours=24)

    update = _make_callback_update(301, "clear:yes")
    context = MagicMock()
    context.bot_data = {"db_pool": db_pool}

    await clear_yes_handler(update, context)

    async with db_pool.acquire() as conn:
        row = await conn.fetchrow("SELECT is_active FROM conversations WHERE id = $1", conv["id"])
        assert row["is_active"] is False

    update.callback_query.edit_message_text.assert_awaited_once()
    args, _ = update.callback_query.edit_message_text.call_args
    assert "tozalandi" in args[0].lower()


@pytest.mark.asyncio
async def test_clear_no_keeps_conversation(db_pool):
    await upsert_user(db_pool, 302, "u", "U", None, "uz")
    conv = await get_or_create_active(db_pool, 302, timeout_hours=24)

    update = _make_callback_update(302, "clear:no")
    context = MagicMock()
    context.bot_data = {"db_pool": db_pool}

    await clear_no_handler(update, context)

    async with db_pool.acquire() as conn:
        row = await conn.fetchrow("SELECT is_active FROM conversations WHERE id = $1", conv["id"])
        assert row["is_active"] is True

    update.callback_query.edit_message_text.assert_awaited_once()
    args, _ = update.callback_query.edit_message_text.call_args
    assert "bekor" in args[0].lower()
