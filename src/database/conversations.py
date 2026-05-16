import logging

import asyncpg

logger = logging.getLogger(__name__)


async def get_or_create_active(pool: asyncpg.Pool, user_id: int, timeout_hours: int) -> dict:
    """Return active conversation for user, creating new one if needed.

    Closes (sets is_active=FALSE) any active conversation older than
    timeout_hours and creates a fresh one.
    """
    async with pool.acquire() as conn:
        async with conn.transaction():
            row = await conn.fetchrow(
                """
                SELECT id, user_id, started_at, last_message_at, is_active
                FROM conversations
                WHERE user_id = $1 AND is_active = TRUE
                ORDER BY id DESC
                LIMIT 1
                FOR UPDATE
                """,
                user_id,
            )

            if row is not None:
                stale = await conn.fetchval(
                    """
                    SELECT last_message_at < NOW() - ($1 || ' hours')::INTERVAL
                    FROM conversations WHERE id = $2
                    """,
                    str(timeout_hours),
                    row["id"],
                )
                if not stale:
                    return dict(row)
                await conn.execute(
                    "UPDATE conversations SET is_active = FALSE WHERE id = $1",
                    row["id"],
                )

            new_row = await conn.fetchrow(
                """
                INSERT INTO conversations (user_id) VALUES ($1)
                RETURNING id, user_id, started_at, last_message_at, is_active
                """,
                user_id,
            )
            logger.info("Created new conversation %s for user %s", new_row["id"], user_id)
            return dict(new_row)


async def add_message(pool: asyncpg.Pool, conversation_id: int, role: str, content: str) -> None:
    """Append a message to a conversation and update last_message_at."""
    if role not in ("user", "model"):
        raise ValueError(f"Invalid role: {role}")
    async with pool.acquire() as conn:
        async with conn.transaction():
            await conn.execute(
                "INSERT INTO messages (conversation_id, role, content) VALUES ($1, $2, $3)",
                conversation_id,
                role,
                content,
            )
            await conn.execute(
                "UPDATE conversations SET last_message_at = NOW() WHERE id = $1",
                conversation_id,
            )


async def get_recent_messages(pool: asyncpg.Pool, conversation_id: int, limit: int) -> list[dict]:
    """Return the most recent N messages ordered chronologically (oldest first)."""
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            """
            SELECT id, conversation_id, role, content, created_at FROM (
                SELECT id, conversation_id, role, content, created_at
                FROM messages
                WHERE conversation_id = $1
                ORDER BY id DESC
                LIMIT $2
            ) recent
            ORDER BY id ASC
            """,
            conversation_id,
            limit,
        )
        return [dict(r) for r in rows]


async def close_active(pool: asyncpg.Pool, user_id: int) -> None:
    """Mark the user's active conversation as closed. No-op if none active."""
    async with pool.acquire() as conn:
        await conn.execute(
            "UPDATE conversations SET is_active = FALSE WHERE user_id = $1 AND is_active = TRUE",
            user_id,
        )
