"""Google OAuth helpers: state signing, auth URL, code exchange."""

import logging
import os

# Google may return scopes in a different order or expand 'email' to
# 'userinfo.email'. Tell oauthlib to relax the scope-equality check.
os.environ.setdefault("OAUTHLIB_RELAX_TOKEN_SCOPE", "1")

from datetime import UTC  # noqa: E402

from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer  # noqa: E402

logger = logging.getLogger(__name__)

SCOPES = [
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/gmail.send",
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/drive.file",
    "openid",
    "email",
]

STATE_SALT = "rize-oauth-state"
STATE_MAX_AGE_SECONDS = 600  # 10 minutes


class StateError(Exception):
    """Raised when state token is invalid or expired."""


def make_state_serializer(secret: str) -> URLSafeTimedSerializer:
    """Build a signer for OAuth state tokens. `secret` is BOT_TOKEN or similar."""
    return URLSafeTimedSerializer(secret, salt=STATE_SALT)


def sign_state(serializer: URLSafeTimedSerializer, user_id: int) -> str:
    return serializer.dumps({"user_id": user_id})


def verify_state(serializer: URLSafeTimedSerializer, state: str) -> int:
    """Return user_id from signed state, or raise StateError."""
    try:
        data = serializer.loads(state, max_age=STATE_MAX_AGE_SECONDS)
    except SignatureExpired as e:
        raise StateError("state expired") from e
    except BadSignature as e:
        raise StateError("invalid signature") from e

    if not isinstance(data, dict) or "user_id" not in data:
        raise StateError("malformed state")
    return int(data["user_id"])


def build_flow(client_id: str, client_secret: str, redirect_uri: str):
    """Build a google_auth_oauthlib Flow. Imported lazily to keep tests fast."""
    from google_auth_oauthlib.flow import Flow

    client_config = {
        "web": {
            "client_id": client_id,
            "client_secret": client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [redirect_uri],
        }
    }
    flow = Flow.from_client_config(client_config, scopes=SCOPES, redirect_uri=redirect_uri)
    return flow


def build_auth_url(client_id: str, client_secret: str, redirect_uri: str, state: str) -> str:
    """Generate the Google OAuth consent URL."""
    flow = build_flow(client_id, client_secret, redirect_uri)
    auth_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
        state=state,
    )
    return auth_url


def exchange_code(client_id: str, client_secret: str, redirect_uri: str, code: str) -> dict:
    """Exchange auth code for tokens.

    Returns dict with: access_token, refresh_token, expires_in (seconds), scopes (str).
    """
    flow = build_flow(client_id, client_secret, redirect_uri)
    flow.fetch_token(code=code)
    creds = flow.credentials

    # expiry is timezone-naive UTC from google-auth; convert to delta in seconds.
    from datetime import datetime

    expires_in = max(1, int((creds.expiry.replace(tzinfo=UTC) - datetime.now(UTC)).total_seconds()))

    return {
        "access_token": creds.token,
        "refresh_token": creds.refresh_token or "",
        "expires_in": expires_in,
        "scopes": " ".join(creds.scopes or []),
    }
