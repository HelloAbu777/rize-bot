import logging

from telegram import Update
from telegram.ext import ContextTypes

from src.keyboards.main_menu import build_action_panel
from src.locales import uz

logger = logging.getLogger(__name__)


def _render_help(config) -> str:
    return uz.HELP_MSG.format(
        support_username=config.support_username,
        app_version=config.app_version,
    )


async def help_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    config = context.bot_data["config"]
    await query.message.reply_text(
        _render_help(config),
        reply_markup=build_action_panel(),
    )
    logger.debug("User %s opened help (callback)", update.effective_user.id)


async def help_command_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    config = context.bot_data["config"]
    await update.message.reply_text(
        _render_help(config),
        reply_markup=build_action_panel(),
    )
    logger.debug("User %s opened help (command)", update.effective_user.id)
