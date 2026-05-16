import logging

from telegram import Update
from telegram.ext import ContextTypes

from src.keyboards.main_menu import build_reply_keyboard
from src.locales import uz

logger = logging.getLogger(__name__)


def render_help(config) -> str:
    return uz.HELP_MSG.format(
        support_username=config.support_username,
        app_version=config.app_version,
    )


async def help_command_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    config = context.bot_data["config"]
    await update.message.reply_text(render_help(config), reply_markup=build_reply_keyboard())
    logger.debug("User %s opened help", update.effective_user.id)
