import logging

from telegram import Update
from telegram.ext import ContextTypes

from src.database.users import touch_last_active
from src.locales import uz

logger = logging.getLogger(__name__)


async def unknown_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    pool = context.bot_data["db_pool"]
    user_id = update.effective_user.id
    await touch_last_active(pool, user_id)
    await update.message.reply_text(uz.UNKNOWN_TEXT_MSG)
    logger.debug("User %s sent unknown text", user_id)
