import logging

from telegram import Update
from telegram.ext import ContextTypes

from src.keyboards.main_menu import build_action_panel
from src.locales import uz

logger = logging.getLogger(__name__)


async def non_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle voice, photo, document, sticker, etc. with a polite reply."""
    await update.message.reply_text(
        uz.NON_TEXT_MSG,
        reply_markup=build_action_panel(),
    )
    logger.debug("User %s sent non-text media", update.effective_user.id)
