import logging
from pathlib import Path

import asyncpg

logger = logging.getLogger(__name__)

SCHEMA_PATH = Path(__file__).parent / "schema.sql"


async def create_pool(
    host: str, port: int, database: str, user: str, password: str
) -> asyncpg.Pool:
    pool = await asyncpg.create_pool(
        host=host,
        port=port,
        database=database,
        user=user,
        password=password,
        min_size=1,
        max_size=10,
        command_timeout=10,
    )
    logger.info("DB pool created: %s@%s:%s/%s", user, host, port, database)
    return pool


async def init_schema(pool: asyncpg.Pool) -> None:
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    async with pool.acquire() as conn:
        await conn.execute(schema_sql)
    logger.info("Schema initialized")


async def close_pool(pool: asyncpg.Pool) -> None:
    await pool.close()
    logger.info("DB pool closed")
