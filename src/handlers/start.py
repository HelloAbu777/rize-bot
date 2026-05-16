import logging

from telegram import Update
from telegram.ext import ContextTypes

from src.database.users import upsert_user
from src.keyboards.main_menu import build_reply_keyboard
from src.locales import uz

logger = logging.getLogger(__name__)


async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    pool = context.bot_data["db_pool"]

    is_new = await upsert_user(
        pool,
        telegram_id=user.id,
        username=user.username,
        first_name=user.first_name,
        last_name=user.last_name,
        language_code=user.language_code or "uz",
    )

    logger.info(
        "User %s started bot (new=%s, username=%s)",
        user.id,
        is_new,
        user.username,
    )

    await update.message.reply_text(
        uz.WELCOME_MSG.format(first_name=user.first_name or "do'st"),
        reply_markup=build_reply_keyboard(),
    )
