from dataclasses import dataclass
from pathlib import Path

from dotenv import dotenv_values


@dataclass(frozen=True)
class Config:
    bot_token: str
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str
    log_level: str
    log_file: str
    app_version: str
    support_username: str

    def masked_bot_token(self) -> str:
        return "****" + self.bot_token[-4:]


def load_config(env_path: Path | str = ".env") -> Config:
    values = dotenv_values(env_path)

    required = ["BOT_TOKEN", "DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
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
    )
