import logging

from telegram import Update
from telegram.ext import ContextTypes

from src.database.conversations import close_active
from src.keyboards.confirm import build_clear_confirm
from src.keyboards.main_menu import build_action_panel
from src.locales import uz

logger = logging.getLogger(__name__)


async def clear_confirm_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        uz.CLEAR_CONFIRM_MSG,
        reply_markup=build_clear_confirm(),
    )


async def clear_yes_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    pool = context.bot_data["db_pool"]
    user_id = update.effective_user.id

    await close_active(pool, user_id)
    logger.info("User %s cleared conversation history", user_id)

    await query.edit_message_text(
        uz.CLEAR_DONE_MSG,
        reply_markup=build_action_panel(),
    )


async def clear_no_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(
        uz.CLEAR_CANCELLED_MSG,
        reply_markup=build_action_panel(),
    )
