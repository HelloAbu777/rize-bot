import logging

from telegram import Update
from telegram.ext import ContextTypes

from src.locales import uz

logger = logging.getLogger(__name__)


async def stub_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Triggered when user presses Calendar/Gmail/Drive reply keyboard buttons."""
    await update.message.reply_text(uz.COMING_SOON)
    logger.debug("User %s pressed stub button %r", update.effective_user.id, update.message.text)
