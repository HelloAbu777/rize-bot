import logging

from telegram import Update
from telegram.ext import ContextTypes

from src.gauth.oauth import build_auth_url, sign_state
from src.gauth.tokens import delete_tokens, is_connected
from src.keyboards.main_menu import build_reply_keyboard
from src.locales import uz

logger = logging.getLogger(__name__)


async def google_link_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Triggered when user presses the '🔐 Google ulash' reply keyboard button."""
    config = context.bot_data["config"]
    if not config.google_oauth_enabled():
        await update.message.reply_text(
            uz.GOOGLE_NOT_CONFIGURED_MSG, reply_markup=build_reply_keyboard()
        )
        return

    pool = context.bot_data["db_pool"]
    user_id = update.effective_user.id

    if await is_connected(pool, user_id):
        await update.message.reply_text(
            uz.GOOGLE_ALREADY_CONNECTED_MSG, reply_markup=build_reply_keyboard()
        )
        return

    state_serializer = context.bot_data["state_serializer"]
    state = sign_state(state_serializer, user_id)
    auth_url = build_auth_url(
        client_id=config.google_client_id,
        client_secret=config.google_client_secret,
        redirect_uri=config.google_redirect_uri,
        state=state,
    )

    await update.message.reply_text(
        uz.GOOGLE_LINK_PROMPT.format(url=auth_url),
        reply_markup=build_reply_keyboard(),
        disable_web_page_preview=True,
    )
    logger.info("Sent Google OAuth URL to user %s", user_id)


async def google_disconnect_command_handler(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    pool = context.bot_data["db_pool"]
    user_id = update.effective_user.id

    deleted = await delete_tokens(pool, user_id)
    msg = uz.GOOGLE_DISCONNECTED_MSG if deleted else uz.GOOGLE_NOTHING_TO_DISCONNECT
    await update.message.reply_text(msg, reply_markup=build_reply_keyboard())
    logger.info("User %s ran /disconnect (deleted=%s)", user_id, deleted)
