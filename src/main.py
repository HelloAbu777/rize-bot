import asyncio
import logging

import uvicorn
from telegram import Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from src.ai.client import GeminiClient
from src.ai.composite import CompositeAIClient
from src.ai.grok_client import GrokClient
from src.ai.prompts import build_system_prompt
from src.ai.rate_limiter import RateLimiter
from src.config import load_config
from src.database.pool import close_pool, create_pool, init_schema
from src.gauth.oauth import make_state_serializer
from src.gauth.tokens import TokenCipher
from src.handlers.ai_chat import ai_chat_handler
from src.handlers.clear import clear_no_handler, clear_yes_handler
from src.handlers.errors import error_handler
from src.handlers.google_link import google_disconnect_command_handler
from src.handlers.help import help_command_handler
from src.handlers.non_text import non_text_handler
from src.handlers.settings import settings_command_handler
from src.handlers.start import start_handler
from src.handlers.voice import voice_handler
from src.logger import setup_logger
from src.reminders import reminder_loop
from src.tools import calendar as calendar_tools
from src.tools import drive as drive_tools
from src.tools import gmail as gmail_tools
from src.tools import schedule as schedule_tools
from src.tools.registry import ToolRegistry
from src.webserver import build_app

logger = logging.getLogger(__name__)


async def post_init(application: Application) -> None:
    config = application.bot_data["config"]
    pool = await create_pool(
        config.db_host,
        config.db_port,
        config.db_name,
        config.db_user,
        config.db_password,
    )
    await init_schema(pool)
    application.bot_data["db_pool"] = pool

    gemini = GeminiClient(
        api_key=config.gemini_api_key,
        model=config.gemini_model,
        system_prompt=build_system_prompt,
        temperature=config.gemini_temperature,
        max_output_tokens=config.gemini_max_output_tokens,
        timeout_seconds=config.gemini_timeout_seconds,
    )

    grok = None
    if config.grok_enabled():
        grok = GrokClient(
            api_key=config.grok_api_key,
            model=config.grok_model,
            system_prompt=build_system_prompt,
            temperature=config.gemini_temperature,
            max_output_tokens=config.gemini_max_output_tokens,
            timeout_seconds=config.gemini_timeout_seconds,
            base_url=config.grok_base_url,
        )

    provider = config.ai_provider
    if provider == "grok" and grok is not None:
        # Grok primary, Gemini fallback (for audio especially)
        ai_client = CompositeAIClient(primary=grok, secondary=gemini, primary_name="grok")
        active = "grok (primary) + gemini (fallback)"
    elif provider == "gemini":
        # Gemini only
        ai_client = CompositeAIClient(primary=gemini, secondary=None, primary_name="gemini")
        active = "gemini only"
    else:
        # auto: Gemini primary, Grok fallback if available
        ai_client = CompositeAIClient(primary=gemini, secondary=grok, primary_name="gemini")
        active = "gemini (primary) + grok (fallback)" if grok else "gemini only"

    application.bot_data["ai_client"] = ai_client
    logger.info("AI provider: %s (mode=%s)", active, provider)

    rate_limiter = RateLimiter(max_per_minute=config.ai_rate_limit_per_minute)
    application.bot_data["rate_limiter"] = rate_limiter

    state_serializer = make_state_serializer(config.bot_token)
    application.bot_data["state_serializer"] = state_serializer

    # Scheduling works without Google — register it always.
    registry = ToolRegistry()
    schedule_tools.register(registry, pool)

    if config.google_oauth_enabled():
        calendar_tools.register(registry)
        gmail_tools.register(registry)
        drive_tools.register(registry)

    application.bot_data["tool_registry"] = registry
    logger.info("Registered %d AI tools: %s", len(registry.names()), ", ".join(registry.names()))

    cipher = None
    if config.google_oauth_enabled():
        cipher = TokenCipher(config.token_encryption_key)
        application.bot_data["token_cipher"] = cipher

        app = build_app(config, pool, cipher, state_serializer)
        uv_config = uvicorn.Config(
            app,
            host=config.oauth_callback_host,
            port=config.oauth_callback_port,
            log_level="warning",
            access_log=False,
        )
        server = uvicorn.Server(uv_config)
        application.bot_data["uvicorn_server"] = server
        task = asyncio.create_task(server.serve())
        application.bot_data["uvicorn_task"] = task
        logger.info(
            "OAuth callback server listening on %s:%s",
            config.oauth_callback_host,
            config.oauth_callback_port,
        )
    else:
        logger.info(
            "Google OAuth not configured (GOOGLE_CLIENT_ID empty) — skipping callback server"
        )

    reminder_task = asyncio.create_task(reminder_loop(pool, cipher, application.bot, config))
    application.bot_data["reminder_task"] = reminder_task
    logger.info("Reminder loop started")

    logger.info(
        "R.I.Z.E bot started (version=%s, token=%s, model=%s)",
        config.app_version,
        config.masked_bot_token(),
        config.gemini_model,
    )


async def post_shutdown(application: Application) -> None:
    import contextlib

    reminder_task = application.bot_data.get("reminder_task")
    if reminder_task is not None:
        reminder_task.cancel()
        with contextlib.suppress(asyncio.CancelledError, Exception):
            await reminder_task

    server = application.bot_data.get("uvicorn_server")
    task = application.bot_data.get("uvicorn_task")
    if server is not None:
        server.should_exit = True
    if task is not None:
        try:
            await asyncio.wait_for(task, timeout=5)
        except (TimeoutError, asyncio.CancelledError):
            task.cancel()

    pool = application.bot_data.get("db_pool")
    if pool:
        await close_pool(pool)
    logger.info("R.I.Z.E bot stopped")


def main() -> None:
    config = load_config()
    setup_logger(config.log_level, config.log_file)

    application = (
        Application.builder()
        .token(config.bot_token)
        .connect_timeout(30.0)
        .read_timeout(30.0)
        .write_timeout(30.0)
        .pool_timeout(30.0)
        .post_init(post_init)
        .post_shutdown(post_shutdown)
        .build()
    )

    application.bot_data["config"] = config

    # Commands
    application.add_handler(CommandHandler("start", start_handler))
    application.add_handler(CommandHandler("help", help_command_handler))
    application.add_handler(CommandHandler("settings", settings_command_handler))
    application.add_handler(CommandHandler("disconnect", google_disconnect_command_handler))

    # Inline callback queries (transient confirm dialogs only)
    application.add_handler(CallbackQueryHandler(clear_yes_handler, pattern="^clear:yes$"))
    application.add_handler(CallbackQueryHandler(clear_no_handler, pattern="^clear:no$"))

    # Text -> AI (also routes reply-keyboard button taps internally)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, ai_chat_handler))

    # Voice -> AI multimodal
    application.add_handler(MessageHandler(filters.VOICE, voice_handler))

    # Other non-text media
    application.add_handler(
        MessageHandler(
            filters.PHOTO | filters.AUDIO | filters.Document.ALL | filters.Sticker.ALL,
            non_text_handler,
        )
    )

    application.add_error_handler(error_handler)

    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
