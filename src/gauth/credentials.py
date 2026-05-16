"""Load and refresh Google OAuth credentials per user."""

import asyncio
import logging
from datetime import UTC, datetime

import asyncpg

from src.gauth.tokens import TokenCipher, aware_expires_at, load_tokens, save_tokens

logger = logging.getLogger(__name__)


async def get_credentials(
    pool: asyncpg.Pool, cipher: TokenCipher, user_id: int, client_id: str, client_secret: str
):
    """Return google.oauth2.credentials.Credentials for the user, refreshed if needed.

    Returns None if the user has not connected Google.
    """
    tokens = await load_tokens(pool, cipher, user_id)
    if tokens is None:
        return None

    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials

    creds = Credentials(
        token=tokens["access_token"],
        refresh_token=tokens["refresh_token"] or None,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=client_id,
        client_secret=client_secret,
        scopes=tokens["scopes"].split() if tokens["scopes"] else None,
    )

    expires_at = tokens["expires_at"]
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)

    needs_refresh = (expires_at <= datetime.now(UTC) or not creds.token) and creds.refresh_token

    if needs_refresh:
        loop = asyncio.get_event_loop()
        try:
            await loop.run_in_executor(None, creds.refresh, Request())
        except Exception:
            logger.exception("Token refresh failed for user %s", user_id)
            return None

        new_expiry_seconds = max(
            60, int((creds.expiry.replace(tzinfo=UTC) - datetime.now(UTC)).total_seconds())
        )
        await save_tokens(
            pool,
            cipher,
            user_id,
            access_token=creds.token,
            refresh_token=creds.refresh_token or tokens["refresh_token"],
            scopes=" ".join(creds.scopes or []),
            expires_at=aware_expires_at(new_expiry_seconds),
        )
        logger.debug("Refreshed Google token for user %s", user_id)

    return creds
