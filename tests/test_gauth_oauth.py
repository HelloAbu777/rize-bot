import pytest

from src.gauth.oauth import (
    StateError,
    make_state_serializer,
    sign_state,
    verify_state,
)


def test_state_sign_verify_roundtrip():
    s = make_state_serializer("secret-token")
    token = sign_state(s, 123456789)
    assert verify_state(s, token) == 123456789


def test_state_wrong_secret_fails():
    s1 = make_state_serializer("secret-A")
    s2 = make_state_serializer("secret-B")
    token = sign_state(s1, 42)
    with pytest.raises(StateError):
        verify_state(s2, token)


def test_state_tampered_fails():
    s = make_state_serializer("secret-token")
    token = sign_state(s, 42)
    tampered = token + "x"
    with pytest.raises(StateError):
        verify_state(s, tampered)


def test_state_malformed_payload_fails():
    """A signed but non-dict payload should be rejected."""
    from itsdangerous import URLSafeTimedSerializer

    from src.gauth.oauth import STATE_SALT

    s = URLSafeTimedSerializer("secret-token", salt=STATE_SALT)
    # Sign a string, not the expected dict
    token = s.dumps("not-a-dict")
    with pytest.raises(StateError):
        verify_state(make_state_serializer("secret-token"), token)
