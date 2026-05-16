import asyncio

import pytest

from src.database.conversations import (
    add_message,
    close_active,
    get_or_create_active,
    get_recent_messages,
)
from src.database.users import upsert_user


@pytest.mark.asyncio
async def test_get_or_create_active_creates_new(db_pool):
    await upsert_user(db_pool, 100, "u", "U", None, "uz")
    conv = await get_or_create_active(db_pool, 100, timeout_hours=24)
    assert conv["user_id"] == 100
    assert conv["is_active"] is True
    assert conv["id"] is not None


@pytest.mark.asyncio
async def test_get_or_create_active_returns_existing(db_pool):
    await upsert_user(db_pool, 101, "u", "U", None, "uz")
    conv1 = await get_or_create_active(db_pool, 101, timeout_hours=24)
    conv2 = await get_or_create_active(db_pool, 101, timeout_hours=24)
    assert conv1["id"] == conv2["id"]


@pytest.mark.asyncio
async def test_get_or_create_active_creates_new_when_stale(db_pool):
    await upsert_user(db_pool, 102, "u", "U", None, "uz")
    conv1 = await get_or_create_active(db_pool, 102, timeout_hours=24)
    async with db_pool.acquire() as conn:
        await conn.execute(
            "UPDATE conversations SET last_message_at = NOW() - INTERVAL '25 hours' WHERE id = $1",
            conv1["id"],
        )
    conv2 = await get_or_create_active(db_pool, 102, timeout_hours=24)
    assert conv2["id"] != conv1["id"]
    async with db_pool.acquire() as conn:
        old = await conn.fetchrow("SELECT is_active FROM conversations WHERE id = $1", conv1["id"])
        assert old["is_active"] is False


@pytest.mark.asyncio
async def test_add_message_inserts(db_pool):
    await upsert_user(db_pool, 103, "u", "U", None, "uz")
    conv = await get_or_create_active(db_pool, 103, timeout_hours=24)
    await add_message(db_pool, conv["id"], "user", "Salom")
    await add_message(db_pool, conv["id"], "model", "Assalomu alaykum!")
    msgs = await get_recent_messages(db_pool, conv["id"], limit=10)
    assert len(msgs) == 2
    assert msgs[0]["role"] == "user"
    assert msgs[0]["content"] == "Salom"
    assert msgs[1]["role"] == "model"


@pytest.mark.asyncio
async def test_add_message_updates_conversation_last_message_at(db_pool):
    await upsert_user(db_pool, 104, "u", "U", None, "uz")
    conv = await get_or_create_active(db_pool, 104, timeout_hours=24)
    async with db_pool.acquire() as conn:
        before = await conn.fetchval(
            "SELECT last_message_at FROM conversations WHERE id = $1", conv["id"]
        )
    await asyncio.sleep(0.05)
    await add_message(db_pool, conv["id"], "user", "Test")
    async with db_pool.acquire() as conn:
        after = await conn.fetchval(
            "SELECT last_message_at FROM conversations WHERE id = $1", conv["id"]
        )
    assert after > before


@pytest.mark.asyncio
async def test_get_recent_messages_respects_limit(db_pool):
    await upsert_user(db_pool, 105, "u", "U", None, "uz")
    conv = await get_or_create_active(db_pool, 105, timeout_hours=24)
    for i in range(10):
        await add_message(db_pool, conv["id"], "user", f"msg-{i}")
    msgs = await get_recent_messages(db_pool, conv["id"], limit=3)
    assert len(msgs) == 3
    assert msgs[0]["content"] == "msg-7"
    assert msgs[2]["content"] == "msg-9"


@pytest.mark.asyncio
async def test_close_active_marks_inactive(db_pool):
    await upsert_user(db_pool, 106, "u", "U", None, "uz")
    conv = await get_or_create_active(db_pool, 106, timeout_hours=24)
    await close_active(db_pool, 106)
    async with db_pool.acquire() as conn:
        row = await conn.fetchrow("SELECT is_active FROM conversations WHERE id = $1", conv["id"])
        assert row["is_active"] is False


@pytest.mark.asyncio
async def test_close_active_noop_when_no_active(db_pool):
    await upsert_user(db_pool, 107, "u", "U", None, "uz")
    await close_active(db_pool, 107)
