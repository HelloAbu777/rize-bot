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
    # Gemini
    gemini_api_key: str
    gemini_model: str
    gemini_timeout_seconds: int
    gemini_temperature: float
    gemini_max_output_tokens: int
    # AI conversation
    ai_history_limit: int
    ai_conversation_timeout_hours: int
    ai_rate_limit_per_minute: int

    def masked_bot_token(self) -> str:
        return "****" + self.bot_token[-4:]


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
        gemini_api_key=values["GEMINI_API_KEY"],
        gemini_model=values.get("GEMINI_MODEL") or "gemini-2.5-flash",
        gemini_timeout_seconds=int(values.get("GEMINI_TIMEOUT_SECONDS") or 30),
        gemini_temperature=float(values.get("GEMINI_TEMPERATURE") or 0.7),
        gemini_max_output_tokens=int(values.get("GEMINI_MAX_OUTPUT_TOKENS") or 2048),
        ai_history_limit=int(values.get("AI_HISTORY_LIMIT") or 200),
        ai_conversation_timeout_hours=int(values.get("AI_CONVERSATION_TIMEOUT_HOURS") or 24),
        ai_rate_limit_per_minute=int(values.get("AI_RATE_LIMIT_PER_MINUTE") or 20),
    )
