import logging

from telegram import Update
from telegram.ext import ContextTypes

from src.keyboards.main_menu import build_main_menu
from src.locales import uz

logger = logging.getLogger(__name__)


async def back_to_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle `menu:main` callback — edit current message back to main menu."""
    query = update.callback_query
    await query.answer()

    user = update.effective_user
    await query.edit_message_text(
        uz.WELCOME_MSG.format(first_name=user.first_name or "do'st"),
        reply_markup=build_main_menu(),
    )
    logger.debug("User %s returned to main menu", user.id)
