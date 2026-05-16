from pathlib import Path

import pytest_asyncio

from src.config import load_config
from src.database.pool import close_pool, create_pool, init_schema


@pytest_asyncio.fixture
async def db_pool():
    config = load_config(env_path=Path(".env.test"))
    pool = await create_pool(
        config.db_host,
        config.db_port,
        config.db_name,
        config.db_user,
        config.db_password,
    )
    await init_schema(pool)
    async with pool.acquire() as conn:
        await conn.execute("TRUNCATE TABLE messages, conversations, users RESTART IDENTITY CASCADE")
    yield pool
    await close_pool(pool)
