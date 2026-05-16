import pytest

from src.config import Config, load_config


def _minimal_env(extras: str = "") -> str:
    return (
        "BOT_TOKEN=test_token\n"
        "DB_HOST=localhost\n"
        "DB_PORT=5432\n"
        "DB_NAME=test_db\n"
        "DB_USER=test_user\n"
        "DB_PASSWORD=test_pass\n"
        "GEMINI_API_KEY=test_gemini_key\n" + extras
    )


def test_load_config_reads_all_required_fields(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        _minimal_env(
            "LOG_LEVEL=DEBUG\n"
            "LOG_FILE=logs/test.log\n"
            "APP_VERSION=0.0.1\n"
            "SUPPORT_USERNAME=support\n"
        )
    )
    config = load_config(env_path=env_file)
    assert config.bot_token == "test_token"
    assert config.db_host == "localhost"
    assert config.db_port == 5432
    assert config.db_name == "test_db"
    assert config.db_user == "test_user"
    assert config.db_password == "test_pass"
    assert config.log_level == "DEBUG"
    assert config.log_file == "logs/test.log"
    assert config.app_version == "0.0.1"
    assert config.support_username == "support"


def test_load_config_missing_bot_token_raises(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("DB_HOST=localhost\n")
    with pytest.raises(ValueError, match="BOT_TOKEN"):
        load_config(env_path=env_file)


def test_load_config_default_log_level(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(_minimal_env())
    config = load_config(env_path=env_file)
    assert config.log_level == "INFO"
    assert config.log_file == "logs/rize_bot.log"


def test_masked_bot_token():
    config = Config(
        bot_token="1234567890:ABCDEFGHIJKLMNOP",
        db_host="h",
        db_port=5432,
        db_name="n",
        db_user="u",
        db_password="p",
        log_level="INFO",
        log_file="logs/x.log",
        app_version="1",
        support_username="s",
        ai_provider="auto",
        gemini_api_key="k",
        gemini_model="gemini-2.5-flash",
        gemini_timeout_seconds=30,
        gemini_temperature=0.7,
        gemini_max_output_tokens=2048,
        grok_api_key="",
        grok_model="grok-2-1212",
        grok_base_url="https://api.x.ai/v1",
        ai_history_limit=200,
        ai_conversation_timeout_hours=24,
        ai_rate_limit_per_minute=20,
        google_client_id="",
        google_client_secret="",
        google_redirect_uri="http://localhost:8080/oauth/callback",
        oauth_callback_host="127.0.0.1",
        oauth_callback_port=8080,
        token_encryption_key="",
    )
    assert config.masked_bot_token() == "****MNOP"


def test_load_config_reads_gemini_fields(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "BOT_TOKEN=t\n"
        "DB_HOST=h\n"
        "DB_PORT=5432\n"
        "DB_NAME=n\n"
        "DB_USER=u\n"
        "DB_PASSWORD=p\n"
        "APP_VERSION=1\n"
        "SUPPORT_USERNAME=s\n"
        "GEMINI_API_KEY=test_key\n"
        "GEMINI_MODEL=gemini-2.5-flash\n"
        "GEMINI_TIMEOUT_SECONDS=30\n"
        "GEMINI_TEMPERATURE=0.7\n"
        "GEMINI_MAX_OUTPUT_TOKENS=2048\n"
        "AI_HISTORY_LIMIT=200\n"
        "AI_CONVERSATION_TIMEOUT_HOURS=24\n"
        "AI_RATE_LIMIT_PER_MINUTE=20\n"
    )
    config = load_config(env_path=env_file)
    assert config.gemini_api_key == "test_key"
    assert config.gemini_model == "gemini-2.5-flash"
    assert config.gemini_timeout_seconds == 30
    assert config.gemini_temperature == 0.7
    assert config.gemini_max_output_tokens == 2048
    assert config.ai_history_limit == 200
    assert config.ai_conversation_timeout_hours == 24
    assert config.ai_rate_limit_per_minute == 20


def test_load_config_missing_gemini_key_raises(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "BOT_TOKEN=t\n" "DB_HOST=h\n" "DB_PORT=5432\n" "DB_NAME=n\n" "DB_USER=u\n" "DB_PASSWORD=p\n"
    )
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        load_config(env_path=env_file)
