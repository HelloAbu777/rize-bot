from datetime import UTC, datetime, timedelta

import pytest
from cryptography.fernet import Fernet

from src.database.users import upsert_user
from src.gauth.tokens import (
    TokenCipher,
    TokenCipherError,
    delete_tokens,
    is_connected,
    load_tokens,
    save_tokens,
)


def _cipher() -> TokenCipher:
    return TokenCipher(Fernet.generate_key().decode())


def test_cipher_roundtrip():
    c = _cipher()
    ct = c.encrypt("hello world")
    assert ct != "hello world"
    assert c.decrypt(ct) == "hello world"


def test_cipher_invalid_key_raises():
    with pytest.raises(ValueError):
        TokenCipher("not_a_valid_fernet_key")


def test_cipher_decrypt_invalid_raises():
    c = _cipher()
    with pytest.raises(TokenCipherError):
        c.decrypt("garbage")


@pytest.mark.asyncio
async def test_save_and_load_tokens(db_pool):
    await upsert_user(db_pool, 500, "u", "U", None, "uz")
    cipher = _cipher()
    expires_at = datetime.now(UTC) + timedelta(seconds=3600)

    await save_tokens(
        db_pool,
        cipher,
        500,
        access_token="access-abc",
        refresh_token="refresh-xyz",
        scopes="scope1 scope2",
        expires_at=expires_at,
    )

    loaded = await load_tokens(db_pool, cipher, 500)
    assert loaded is not None
    assert loaded["user_id"] == 500
    assert loaded["access_token"] == "access-abc"
    assert loaded["refresh_token"] == "refresh-xyz"
    assert loaded["scopes"] == "scope1 scope2"


@pytest.mark.asyncio
async def test_save_tokens_upserts(db_pool):
    await upsert_user(db_pool, 501, "u", "U", None, "uz")
    cipher = _cipher()
    exp = datetime.now(UTC) + timedelta(hours=1)

    await save_tokens(db_pool, cipher, 501, "a1", "r1", "s", exp)
    await save_tokens(db_pool, cipher, 501, "a2", "r2", "s", exp)

    loaded = await load_tokens(db_pool, cipher, 501)
    assert loaded["access_token"] == "a2"
    assert loaded["refresh_token"] == "r2"


@pytest.mark.asyncio
async def test_load_tokens_returns_none_when_missing(db_pool):
    cipher = _cipher()
    assert await load_tokens(db_pool, cipher, 9999) is None


@pytest.mark.asyncio
async def test_is_connected(db_pool):
    await upsert_user(db_pool, 502, "u", "U", None, "uz")
    cipher = _cipher()
    assert await is_connected(db_pool, 502) is False

    await save_tokens(
        db_pool,
        cipher,
        502,
        "a",
        "r",
        "s",
        datetime.now(UTC) + timedelta(hours=1),
    )
    assert await is_connected(db_pool, 502) is True


@pytest.mark.asyncio
async def test_delete_tokens(db_pool):
    await upsert_user(db_pool, 503, "u", "U", None, "uz")
    cipher = _cipher()
    await save_tokens(
        db_pool,
        cipher,
        503,
        "a",
        "r",
        "s",
        datetime.now(UTC) + timedelta(hours=1),
    )
    assert await delete_tokens(db_pool, 503) is True
    assert await delete_tokens(db_pool, 503) is False
    assert await is_connected(db_pool, 503) is False
