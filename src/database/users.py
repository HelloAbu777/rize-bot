import logging

import asyncpg

logger = logging.getLogger(__name__)


async def upsert_user(
    pool: asyncpg.Pool,
    telegram_id: int,
    username: str | None,
    first_name: str | None,
    last_name: str | None,
    language_code: str = "uz",
) -> bool:
    """Insert user or update if exists. Returns True if new user."""
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO users (telegram_id, username, first_name, last_name, language_code)
            VALUES ($1, $2, $3, $4, $5)
            ON CONFLICT (telegram_id) DO UPDATE
            SET username = EXCLUDED.username,
                first_name = EXCLUDED.first_name,
                last_name = EXCLUDED.last_name,
                last_active_at = NOW()
            RETURNING (xmax = 0) AS is_new
            """,
            telegram_id,
            username,
            first_name,
            last_name,
            language_code,
        )
        return bool(row["is_new"])


async def get_user(pool: asyncpg.Pool, telegram_id: int) -> dict | None:
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT * FROM users WHERE telegram_id = $1",
            telegram_id,
        )
        return dict(row) if row else None


async def mark_blocked(pool: asyncpg.Pool, telegram_id: int, blocked: bool) -> None:
    async with pool.acquire() as conn:
        await conn.execute(
            "UPDATE users SET is_blocked = $2 WHERE telegram_id = $1",
            telegram_id,
            blocked,
        )


async def touch_last_active(pool: asyncpg.Pool, telegram_id: int) -> None:
    async with pool.acquire() as conn:
        await conn.execute(
            "UPDATE users SET last_active_at = NOW() WHERE telegram_id = $1",
            telegram_id,
        )
