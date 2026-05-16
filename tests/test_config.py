import pytest

from src.config import Config, load_config


def test_load_config_reads_all_required_fields(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        "BOT_TOKEN=test_token\n"
        "DB_HOST=localhost\n"
        "DB_PORT=5432\n"
        "DB_NAME=test_db\n"
        "DB_USER=test_user\n"
        "DB_PASSWORD=test_pass\n"
        "LOG_LEVEL=DEBUG\n"
        "LOG_FILE=logs/test.log\n"
        "APP_VERSION=0.0.1\n"
        "SUPPORT_USERNAME=support\n"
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
    env_file.write_text(
        "BOT_TOKEN=t\n"
        "DB_HOST=h\n"
        "DB_PORT=5432\n"
        "DB_NAME=n\n"
        "DB_USER=u\n"
        "DB_PASSWORD=p\n"
        "APP_VERSION=1\n"
        "SUPPORT_USERNAME=s\n"
    )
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
    )
    assert config.masked_bot_token() == "****MNOP"
