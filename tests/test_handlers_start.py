from unittest.mock import AsyncMock, MagicMock

import pytest

from src.database.users import get_user, upsert_user
from src.handlers.start import start_handler


@pytest.mark.asyncio
async def test_start_handler_registers_new_user(db_pool):
    update = MagicMock()
    update.effective_user.id = 555
    update.effective_user.username = "newbie"
    update.effective_user.first_name = "Newbie"
    update.effective_user.last_name = None
    update.effective_user.language_code = "uz"
    update.message = MagicMock()
    update.message.reply_text = AsyncMock()

    context = MagicMock()
    context.bot_data = {"db_pool": db_pool}

    await start_handler(update, context)

    user = await get_user(db_pool, 555)
    assert user is not None
    assert user["username"] == "newbie"
    assert user["first_name"] == "Newbie"

    update.message.reply_text.assert_awaited_once()
    args, kwargs = update.message.reply_text.call_args
    assert "Newbie" in args[0]
    assert "reply_markup" in kwargs


@pytest.mark.asyncio
async def test_start_handler_updates_existing_user(db_pool):
    await upsert_user(db_pool, 666, "old", "Old", None, "uz")

    update = MagicMock()
    update.effective_user.id = 666
    update.effective_user.username = "updated"
    update.effective_user.first_name = "Updated"
    update.effective_user.last_name = "Name"
    update.effective_user.language_code = "uz"
    update.message = MagicMock()
    update.message.reply_text = AsyncMock()

    context = MagicMock()
    context.bot_data = {"db_pool": db_pool}

    await start_handler(update, context)

    user = await get_user(db_pool, 666)
    assert user["username"] == "updated"
    assert user["first_name"] == "Updated"
    assert user["last_name"] == "Name"
