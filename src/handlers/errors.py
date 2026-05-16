import logging

from telegram import Update
from telegram.error import Forbidden
from telegram.ext import ContextTypes

from src.database.users import mark_blocked
from src.locales import uz

logger = logging.getLogger(__name__)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    err = context.error

    if isinstance(err, Forbidden):
        if isinstance(update, Update) and update.effective_user:
            pool = context.bot_data.get("db_pool")
            if pool:
                await mark_blocked(pool, update.effective_user.id, True)
            logger.info("User %s blocked the bot", update.effective_user.id)
        return

    logger.error("Unhandled exception: %s", err, exc_info=err)

    if not isinstance(update, Update):
        return

    try:
        if update.callback_query:
            await update.callback_query.answer(uz.GENERIC_ERROR_MSG, show_alert=True)
        elif update.effective_message:
            await update.effective_message.reply_text(uz.GENERIC_ERROR_MSG)
    except Exception as send_err:
        logger.warning("Failed to send error message to user: %s", send_err)
