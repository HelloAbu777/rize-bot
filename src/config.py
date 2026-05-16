from dataclasses import dataclass
from pathlib import Path

from dotenv import dotenv_values


@dataclass(frozen=True)
class Config:
    # Bot
    bot_token: str
    # Database
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str
    # Logging
    log_level: str
    log_file: str
    # App
    app_version: str
    support_username: str
    # AI provider selection: "gemini" | "grok" | "auto"
    ai_provider: str
    # Gemini
    gemini_api_key: str
    gemini_model: str
    gemini_timeout_seconds: int
    gemini_temperature: float
    gemini_max_output_tokens: int
    # Grok (xAI)
    grok_api_key: str
    grok_model: str
    grok_base_url: str
    # AI conversation
    ai_history_limit: int
    ai_conversation_timeout_hours: int
    ai_rate_limit_per_minute: int
    # Google OAuth (optional — only required when Google features enabled)
    google_client_id: str
    google_client_secret: str
    google_redirect_uri: str
    oauth_callback_host: str
    oauth_callback_port: int
    token_encryption_key: str

    def masked_bot_token(self) -> str:
        return "****" + self.bot_token[-4:]

    def google_oauth_enabled(self) -> bool:
        return bool(self.google_client_id and self.google_client_secret)

    def grok_enabled(self) -> bool:
        return bool(self.grok_api_key)


def load_config(env_path: Path | str = ".env") -> Config:
    values = dotenv_values(env_path)

    required = [
        "BOT_TOKEN",
        "DB_HOST",
        "DB_PORT",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD",
        "GEMINI_API_KEY",
    ]
    missing = [k for k in required if not values.get(k)]
    if missing:
        raise ValueError(f"Missing required env vars: {', '.join(missing)}")

    return Config(
        bot_token=values["BOT_TOKEN"],
        db_host=values["DB_HOST"],
        db_port=int(values["DB_PORT"]),
        db_name=values["DB_NAME"],
        db_user=values["DB_USER"],
        db_password=values["DB_PASSWORD"],
        log_level=values.get("LOG_LEVEL") or "INFO",
        log_file=values.get("LOG_FILE") or "logs/rize_bot.log",
        app_version=values.get("APP_VERSION") or "0.0.0",
        support_username=values.get("SUPPORT_USERNAME") or "unknown",
        ai_provider=(values.get("AI_PROVIDER") or "auto").strip().lower(),
        gemini_api_key=values["GEMINI_API_KEY"],
        gemini_model=values.get("GEMINI_MODEL") or "gemini-2.5-flash",
        gemini_timeout_seconds=int(values.get("GEMINI_TIMEOUT_SECONDS") or 30),
        gemini_temperature=float(values.get("GEMINI_TEMPERATURE") or 0.7),
        gemini_max_output_tokens=int(values.get("GEMINI_MAX_OUTPUT_TOKENS") or 2048),
        grok_api_key=values.get("GROK_API_KEY") or "",
        grok_model=values.get("GROK_MODEL") or "grok-2-1212",
        grok_base_url=values.get("GROK_BASE_URL") or "https://api.x.ai/v1",
        ai_history_limit=int(values.get("AI_HISTORY_LIMIT") or 200),
        ai_conversation_timeout_hours=int(values.get("AI_CONVERSATION_TIMEOUT_HOURS") or 24),
        ai_rate_limit_per_minute=int(values.get("AI_RATE_LIMIT_PER_MINUTE") or 20),
        google_client_id=values.get("GOOGLE_CLIENT_ID") or "",
        google_client_secret=values.get("GOOGLE_CLIENT_SECRET") or "",
        google_redirect_uri=values.get("GOOGLE_REDIRECT_URI")
        or "http://localhost:8080/oauth/callback",
        oauth_callback_host=values.get("OAUTH_CALLBACK_HOST") or "127.0.0.1",
        oauth_callback_port=int(values.get("OAUTH_CALLBACK_PORT") or 8080),
        token_encryption_key=values.get("TOKEN_ENCRYPTION_KEY") or "",
    )
