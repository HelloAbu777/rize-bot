"""Encryption helpers and DB CRUD for Google OAuth tokens."""

import logging
from datetime import UTC, datetime

import asyncpg
from cryptography.fernet import Fernet, InvalidToken

logger = logging.getLogger(__name__)


class TokenCipherError(Exception):
    """Raised when encryption/decryption fails."""


class TokenCipher:
    """Wrapper around Fernet for symmetric token encryption."""

    def __init__(self, key: str):
        if not key:
            raise ValueError("TOKEN_ENCRYPTION_KEY is required")
        try:
            self._fernet = Fernet(key.encode() if isinstance(key, str) else key)
        except Exception as e:
            raise ValueError(f"Invalid Fernet key: {e}") from e

    def encrypt(self, plaintext: str) -> str:
        return self._fernet.encrypt(plaintext.encode()).decode()

    def decrypt(self, ciphertext: str) -> str:
        try:
            return self._fernet.decrypt(ciphertext.encode()).decode()
        except InvalidToken as e:
            raise TokenCipherError("Failed to decrypt token") from e


async def save_tokens(
    pool: asyncpg.Pool,
    cipher: TokenCipher,
    user_id: int,
    access_token: str,
    refresh_token: str,
    scopes: str,
    expires_at: datetime,
) -> None:
    """Upsert encrypted tokens for the user."""
    enc_access = cipher.encrypt(access_token)
    enc_refresh = cipher.encrypt(refresh_token)
    async with pool.acquire() as conn:
        await conn.execute(
            """
            INSERT INTO google_tokens
                (user_id, encrypted_access, encrypted_refresh, scopes, expires_at, updated_at)
            VALUES ($1, $2, $3, $4, $5, NOW())
            ON CONFLICT (user_id) DO UPDATE
            SET encrypted_access = EXCLUDED.encrypted_access,
                encrypted_refresh = EXCLUDED.encrypted_refresh,
                scopes = EXCLUDED.scopes,
                expires_at = EXCLUDED.expires_at,
                updated_at = NOW()
            """,
            user_id,
            enc_access,
            enc_refresh,
            scopes,
            expires_at,
        )
    logger.info("Saved Google tokens for user %s", user_id)


async def load_tokens(pool: asyncpg.Pool, cipher: TokenCipher, user_id: int) -> dict | None:
    """Return decrypted tokens dict or None if not connected."""
    async with pool.acquire() as conn:
        row = await conn.fetchrow("SELECT * FROM google_tokens WHERE user_id = $1", user_id)
    if row is None:
        return None
    return {
        "user_id": row["user_id"],
        "access_token": cipher.decrypt(row["encrypted_access"]),
        "refresh_token": cipher.decrypt(row["encrypted_refresh"]),
        "scopes": row["scopes"],
        "expires_at": row["expires_at"],
        "connected_at": row["connected_at"],
    }


async def is_connected(pool: asyncpg.Pool, user_id: int) -> bool:
    async with pool.acquire() as conn:
        row = await conn.fetchrow("SELECT 1 FROM google_tokens WHERE user_id = $1", user_id)
    return row is not None


async def delete_tokens(pool: asyncpg.Pool, user_id: int) -> bool:
    """Delete tokens for user. Returns True if a row was deleted."""
    async with pool.acquire() as conn:
        result = await conn.execute("DELETE FROM google_tokens WHERE user_id = $1", user_id)
    deleted = result.split()[-1] == "1"
    if deleted:
        logger.info("Deleted Google tokens for user %s", user_id)
    return deleted


def aware_expires_at(seconds_from_now: int) -> datetime:
    """Compute an aware UTC datetime N seconds in the future."""
    from datetime import timedelta

    return datetime.now(UTC) + timedelta(seconds=seconds_from_now)
