import logging

from telegram import Update
from telegram.ext import ContextTypes

from src.locales import uz

logger = logging.getLogger(__name__)


async def stub_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle all `stub:*` callbacks with a 'coming soon' alert."""
    query = update.callback_query
    await query.answer(text=uz.COMING_SOON, show_alert=True)
    logger.debug(
        "User %s clicked stub button %s",
        update.effective_user.id,
        query.data,
    )
