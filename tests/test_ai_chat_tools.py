from unittest.mock import AsyncMock, MagicMock

import pytest

from src.ai.rate_limiter import RateLimiter
from src.database.users import upsert_user
from src.handlers.ai_chat import ai_chat_handler
from src.tools.registry import ToolRegistry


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


@pytest.mark.asyncio
async def test_ai_chat_calls_tool_when_requested(db_pool):
    await upsert_user(db_pool, 600, "u", "U", None, "uz")

    # Stub tool registry
    registry = ToolRegistry()
    tool_calls = []

    async def fake_tool(**kwargs):
        tool_calls.append(kwargs)
        return {"ok": True, "result": "done"}

    registry.register(
        name="echo_tool",
        description="echo",
        parameters={"msg": {"type": "string"}},
        required=["msg"],
        fn=fake_tool,
    )

    # AI client: first returns function_call, then final text
    ai_client = MagicMock()
    ai_client.chat_with_tools = AsyncMock(
        return_value={"type": "function_call", "name": "echo_tool", "args": {"msg": "hi"}}
    )
    ai_client.chat_with_tool_result = AsyncMock(return_value="Bajardim!")

    rate_limiter = RateLimiter(max_per_minute=10)
    config = MagicMock()
    config.ai_history_limit = 200
    config.ai_conversation_timeout_hours = 24

    update = _make_update(600, "Echo hi")
    context = MagicMock()
    context.bot_data = {
        "db_pool": db_pool,
        "ai_client": ai_client,
        "rate_limiter": rate_limiter,
        "config": config,
        "tool_registry": registry,
    }

    await ai_chat_handler(update, context)

    assert tool_calls == [{"msg": "hi"}]
    ai_client.chat_with_tool_result.assert_awaited_once()
    args, _ = update.message.reply_text.call_args
    assert args[0] == "Bajardim!"


@pytest.mark.asyncio
async def test_ai_chat_skips_google_tool_when_not_connected(db_pool):
    await upsert_user(db_pool, 601, "u", "U", None, "uz")

    registry = ToolRegistry()

    async def calendar_tool(creds, **kwargs):
        return {"ok": True}

    registry.register(
        name="calendar_create_event",
        description="d",
        parameters={},
        fn=calendar_tool,
    )

    ai_client = MagicMock()
    ai_client.chat_with_tools = AsyncMock(
        return_value={
            "type": "function_call",
            "name": "calendar_create_event",
            "args": {"title": "T", "start_iso": "2026-05-17T15:00:00+05:00"},
        }
    )
    ai_client.chat_with_tool_result = AsyncMock(return_value="Iltimos, Google ulang.")

    rate_limiter = RateLimiter(max_per_minute=10)
    config = MagicMock()
    config.ai_history_limit = 200
    config.ai_conversation_timeout_hours = 24

    update = _make_update(601, "Ertaga uchrashuv yarat")
    context = MagicMock()
    context.bot_data = {
        "db_pool": db_pool,
        "ai_client": ai_client,
        "rate_limiter": rate_limiter,
        "config": config,
        "tool_registry": registry,
        # No token_cipher → Google not configured
    }

    await ai_chat_handler(update, context)

    # Tool result should report Google not configured (cipher missing)
    ai_client.chat_with_tool_result.assert_awaited_once()
    call_kwargs = ai_client.chat_with_tool_result.await_args.args
    tool_result = call_kwargs[4]
    assert tool_result["ok"] is False
