import asyncio

import pytest

from src.database.users import (
    get_user,
    mark_blocked,
    touch_last_active,
    upsert_user,
)


@pytest.mark.asyncio
async def test_upsert_user_inserts_new(db_pool):
    is_new = await upsert_user(
        db_pool,
        telegram_id=111,
        username="john",
        first_name="John",
        last_name="Doe",
        language_code="uz",
    )
    assert is_new is True

    user = await get_user(db_pool, 111)
    assert user is not None
    assert user["telegram_id"] == 111
    assert user["username"] == "john"
    assert user["first_name"] == "John"
    assert user["last_name"] == "Doe"
    assert user["language_code"] == "uz"
    assert user["is_blocked"] is False


@pytest.mark.asyncio
async def test_upsert_user_updates_existing(db_pool):
    await upsert_user(db_pool, 222, "old", "Old", None, "uz")
    is_new = await upsert_user(db_pool, 222, "new", "New", "Name", "uz")
    assert is_new is False

    user = await get_user(db_pool, 222)
    assert user["username"] == "new"
    assert user["first_name"] == "New"
    assert user["last_name"] == "Name"


@pytest.mark.asyncio
async def test_get_user_returns_none_when_missing(db_pool):
    user = await get_user(db_pool, 999)
    assert user is None


@pytest.mark.asyncio
async def test_mark_blocked_sets_flag(db_pool):
    await upsert_user(db_pool, 333, "u", "U", None, "uz")
    await mark_blocked(db_pool, 333, True)
    user = await get_user(db_pool, 333)
    assert user["is_blocked"] is True

    await mark_blocked(db_pool, 333, False)
    user = await get_user(db_pool, 333)
    assert user["is_blocked"] is False


@pytest.mark.asyncio
async def test_touch_last_active_updates_timestamp(db_pool):
    await upsert_user(db_pool, 444, "u", "U", None, "uz")
    user1 = await get_user(db_pool, 444)
    original = user1["last_active_at"]

    await asyncio.sleep(0.05)
    await touch_last_active(db_pool, 444)

    user2 = await get_user(db_pool, 444)
    assert user2["last_active_at"] > original
