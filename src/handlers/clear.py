import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

from src.database.conversations import close_active
from src.locales import uz

logger = logging.getLogger(__name__)


def _confirm_inline() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(uz.BTN_CONFIRM_YES, callback_data="clear:yes"),
                InlineKeyboardButton(uz.BTN_CONFIRM_NO, callback_data="clear:no"),
            ]
        ]
    )


async def clear_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Triggered when user presses the '🧹 Tarixni tozalash' reply keyboard button."""
    await update.message.reply_text(uz.CLEAR_CONFIRM_MSG, reply_markup=_confirm_inline())


async def clear_yes_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    pool = context.bot_data["db_pool"]
    user_id = update.effective_user.id

    await close_active(pool, user_id)
    logger.info("User %s cleared conversation history", user_id)

    await query.edit_message_text(uz.CLEAR_DONE_MSG)


async def clear_no_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(uz.CLEAR_CANCELLED_MSG)
