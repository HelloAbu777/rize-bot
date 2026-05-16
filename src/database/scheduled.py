"""DB CRUD for scheduled (rejalashtirilgan) Telegram messages."""

import logging
from datetime import datetime

import asyncpg

logger = logging.getLogger(__name__)


async def create_scheduled(
    pool: asyncpg.Pool, user_id: int, message: str, send_at: datetime
) -> int:
    """Insert a new scheduled message and return its id."""
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO scheduled_messages (user_id, message, send_at)
            VALUES ($1, $2, $3)
            RETURNING id
            """,
            user_id,
            message,
            send_at,
        )
    logger.info("Scheduled message %s for user %s at %s", row["id"], user_id, send_at.isoformat())
    return int(row["id"])


async def pop_due_messages(pool: asyncpg.Pool, now: datetime) -> list[dict]:
    """Atomically mark as sent and return all messages whose send_at <= now."""
    async with pool.acquire() as conn, conn.transaction():
        rows = await conn.fetch(
            """
            UPDATE scheduled_messages
            SET sent_at = NOW()
            WHERE id IN (
                SELECT id FROM scheduled_messages
                WHERE sent_at IS NULL AND send_at <= $1
                ORDER BY send_at
                FOR UPDATE SKIP LOCKED
            )
            RETURNING id, user_id, message, send_at
            """,
            now,
        )
    return [dict(r) for r in rows]
