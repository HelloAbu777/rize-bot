import logging

from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import ContextTypes

from src.ai.client import GeminiError
from src.database.conversations import (
    add_message,
    get_or_create_active,
    get_recent_messages,
)
from src.database.users import touch_last_active
from src.keyboards.main_menu import build_action_panel
from src.locales import uz

logger = logging.getLogger(__name__)


async def voice_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id

    pool = context.bot_data["db_pool"]
    ai_client = context.bot_data["ai_client"]
    rate_limiter = context.bot_data["rate_limiter"]
    config = context.bot_data["config"]

    if not rate_limiter.check(user_id):
        logger.debug("User %s hit rate limit (voice)", user_id)
        await update.message.reply_text(uz.RATE_LIMITED_MSG)
        return

    await touch_last_active(pool, user_id)

    voice = update.message.voice
    mime_type = voice.mime_type or "audio/ogg"

    try:
        voice_file = await voice.get_file()
        audio_bytes = bytes(await voice_file.download_as_bytearray())
    except Exception:
        logger.exception("Failed to download voice file for user %s", user_id)
        await update.message.reply_text(uz.VOICE_ERROR_MSG, reply_markup=build_action_panel())
        return

    try:
        conv = await get_or_create_active(
            pool, user_id, timeout_hours=config.ai_conversation_timeout_hours
        )
    except Exception:
        logger.exception("Failed to get/create conversation for user %s", user_id)
        await update.message.reply_text(uz.GENERIC_ERROR_MSG, reply_markup=build_action_panel())
        return

    try:
        await update.message.chat.send_action(ChatAction.TYPING)
    except Exception as e:
        logger.debug("Failed to send typing action: %s", e)

    try:
        history_rows = await get_recent_messages(pool, conv["id"], limit=config.ai_history_limit)
        history = [{"role": r["role"], "content": r["content"]} for r in history_rows]

        transcript, reply = await ai_client.chat_with_audio(history, audio_bytes, mime_type)

        if not reply:
            await update.message.reply_text(uz.VOICE_ERROR_MSG, reply_markup=build_action_panel())
            return

        user_msg_content = f"[Audio]: {transcript}" if transcript else "[Audio]"
        await add_message(pool, conv["id"], "user", user_msg_content)
        await add_message(pool, conv["id"], "model", reply)
    except GeminiError:
        logger.warning("Gemini audio error for user %s", user_id)
        await update.message.reply_text(uz.VOICE_ERROR_MSG, reply_markup=build_action_panel())
        return
    except Exception:
        logger.exception("Unexpected error in voice_handler for user %s", user_id)
        await update.message.reply_text(uz.GENERIC_ERROR_MSG, reply_markup=build_action_panel())
        return

    full_reply = (
        f"{uz.VOICE_TRANSCRIBED_PREFIX}{transcript}\n\n{reply}" if transcript else reply
    )

    await update.message.reply_text(full_reply, reply_markup=build_action_panel())
    logger.debug("Replied to voice from user %s in conversation %s", user_id, conv["id"])
