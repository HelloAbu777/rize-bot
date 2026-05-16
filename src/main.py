import logging

from telegram import Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from src.config import load_config
from src.database.pool import close_pool, create_pool, init_schema
from src.handlers.errors import error_handler
from src.handlers.fallback import unknown_text_handler
from src.handlers.help import help_callback_handler, help_command_handler
from src.handlers.menu import back_to_main_menu
from src.handlers.settings import settings_handler
from src.handlers.start import start_handler
from src.handlers.stubs import stub_handler
from src.logger import setup_logger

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
    logger.info(
        "R.I.Z.E bot started (version=%s, token=%s)",
        config.app_version,
        config.masked_bot_token(),
    )


async def post_shutdown(application: Application) -> None:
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

    application.add_handler(CommandHandler("start", start_handler))
    application.add_handler(CommandHandler("help", help_command_handler))

    application.add_handler(CallbackQueryHandler(back_to_main_menu, pattern="^menu:main$"))
    application.add_handler(CallbackQueryHandler(settings_handler, pattern="^menu:settings$"))
    application.add_handler(CallbackQueryHandler(help_callback_handler, pattern="^menu:help$"))
    application.add_handler(CallbackQueryHandler(stub_handler, pattern="^stub:"))

    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown_text_handler))

    application.add_error_handler(error_handler)

    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
