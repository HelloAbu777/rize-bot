import logging

from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import ContextTypes

from src.locales import uz

logger = logging.getLogger(__name__)

FEATURE_HELP = {
    uz.BTN_CALENDAR: uz.FEATURE_HELP_CALENDAR,
    uz.BTN_GMAIL: uz.FEATURE_HELP_GMAIL,
    uz.BTN_DRIVE: uz.FEATURE_HELP_DRIVE,
}


async def stub_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """When user taps Calendar/Gmail/Drive reply-keyboard buttons, show usage examples."""
    text = update.message.text
    help_msg = FEATURE_HELP.get(text, uz.COMING_SOON)
    await update.message.reply_text(help_msg, parse_mode=ParseMode.MARKDOWN)
    logger.debug("Showed feature help for %r to user %s", text, update.effective_user.id)
