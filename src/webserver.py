"""FastAPI app for OAuth callback. Runs alongside the Telegram polling loop."""

import asyncio
import logging

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse

from src.config import Config
from src.gauth.oauth import StateError, exchange_code, verify_state
from src.gauth.tokens import TokenCipher, aware_expires_at, save_tokens

logger = logging.getLogger(__name__)


def _success_page() -> str:
    return """<!doctype html>
<html lang="uz"><head><meta charset="utf-8"><title>R.I.Z.E — Bog'lanish</title>
<style>body{font-family:system-ui,sans-serif;display:flex;align-items:center;justify-content:center;
height:100vh;margin:0;background:#0f172a;color:#f1f5f9}
.card{background:#1e293b;padding:48px;border-radius:16px;text-align:center;max-width:480px;
box-shadow:0 20px 60px rgba(0,0,0,.4)}h1{font-size:28px;margin:0 0 12px}p{opacity:.8;line-height:1.6}
.check{font-size:64px;margin-bottom:16px}</style></head>
<body><div class="card"><div class="check">✅</div>
<h1>Bog'lanish muvaffaqiyatli</h1>
<p>Google akkauntingiz R.I.Z.E botiga ulandi.<br>Telegram'ga qayting va botdan foydalanishda davom eting.</p>
</div></body></html>"""


def _error_page(message: str) -> str:
    return f"""<!doctype html>
<html lang="uz"><head><meta charset="utf-8"><title>Xatolik</title>
<style>body{{font-family:system-ui,sans-serif;display:flex;align-items:center;justify-content:center;
height:100vh;margin:0;background:#0f172a;color:#f1f5f9}}
.card{{background:#1e293b;padding:48px;border-radius:16px;text-align:center;max-width:480px;
box-shadow:0 20px 60px rgba(0,0,0,.4)}}h1{{font-size:28px;margin:0 0 12px;color:#fca5a5}}
p{{opacity:.8;line-height:1.6}}.x{{font-size:64px;margin-bottom:16px}}</style></head>
<body><div class="card"><div class="x">⚠️</div>
<h1>Bog'lanish bekor qilindi</h1><p>{message}</p></div></body></html>"""


def build_app(config: Config, db_pool, cipher: TokenCipher, state_serializer) -> FastAPI:
    app = FastAPI(title="R.I.Z.E OAuth Callback")

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    @app.get("/oauth/callback", response_class=HTMLResponse)
    async def oauth_callback(
        state: str = Query(...),
        code: str | None = Query(None),
        error: str | None = Query(None),
    ):
        if error:
            return HTMLResponse(_error_page(f"Google qaytardi: {error}"), status_code=400)
        if not code:
            return HTMLResponse(_error_page("Kod yo'q"), status_code=400)

        try:
            user_id = verify_state(state_serializer, state)
        except StateError as e:
            return HTMLResponse(_error_page(f"Noto'g'ri so'rov: {e}"), status_code=400)

        try:
            tokens = await asyncio.get_event_loop().run_in_executor(
                None,
                exchange_code,
                config.google_client_id,
                config.google_client_secret,
                config.google_redirect_uri,
                code,
            )
        except Exception as e:
            logger.exception("Token exchange failed")
            return HTMLResponse(
                _error_page(f"Token almashuvi muvaffaqiyatsiz: {e}"), status_code=500
            )

        try:
            await save_tokens(
                db_pool,
                cipher,
                user_id,
                access_token=tokens["access_token"],
                refresh_token=tokens["refresh_token"],
                scopes=tokens["scopes"],
                expires_at=aware_expires_at(tokens["expires_in"]),
            )
        except Exception:
            logger.exception("Failed to save tokens for user %s", user_id)
            return HTMLResponse(_error_page("Tokenlarni saqlashda xato"), status_code=500)

        logger.info("OAuth success for user %s", user_id)
        return HTMLResponse(_success_page())

    return app
