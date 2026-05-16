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
from src.gauth.credentials import get_credentials
from src.keyboards.main_menu import build_action_panel
from src.locales import uz

logger = logging.getLogger(__name__)

NEEDS_GOOGLE_TOOLS = {
    "calendar_create_event",
    "calendar_list_events",
    "gmail_send",
    "gmail_list_recent",
    "drive_upload_text",
    "drive_search",
}


async def _execute_tool(context, user_id, tool_name, args) -> dict:
    """Execute a tool. Returns dict suitable as function_response."""
    config = context.bot_data["config"]
    pool = context.bot_data["db_pool"]
    registry = context.bot_data.get("tool_registry")

    if registry is None or registry.get(tool_name) is None:
        return {"ok": False, "error": "Tool not available"}

    if tool_name in NEEDS_GOOGLE_TOOLS:
        cipher = context.bot_data.get("token_cipher")
        if cipher is None:
            return {"ok": False, "error": "Google integration is not configured."}
        creds = await get_credentials(
            pool, cipher, user_id, config.google_client_id, config.google_client_secret
        )
        if creds is None:
            return {
                "ok": False,
                "error": "User has not connected Google. Ask them to use the '🔐 Google ulash' button.",
            }
        return await registry.execute(tool_name, args, creds=creds)

    return await registry.execute(tool_name, args)


async def ai_chat_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    text = update.message.text

    pool = context.bot_data["db_pool"]
    ai_client = context.bot_data["ai_client"]
    rate_limiter = context.bot_data["rate_limiter"]
    config = context.bot_data["config"]
    registry = context.bot_data.get("tool_registry")
    tool_declarations = registry.to_gemini_declarations() if registry else []

    if not rate_limiter.check(user_id):
        logger.debug("User %s hit rate limit", user_id)
        await update.message.reply_text(uz.RATE_LIMITED_MSG)
        return

    await touch_last_active(pool, user_id)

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

        await add_message(pool, conv["id"], "user", text)

        if tool_declarations:
            first = await ai_client.chat_with_tools(history, text, tool_declarations)
        else:
            reply = await ai_client.chat(history, text)
            first = {"type": "text", "text": reply}

        if first["type"] == "function_call":
            tool_name = first["name"]
            args = first["args"]
            logger.info("AI requested tool %s for user %s", tool_name, user_id)
            tool_result = await _execute_tool(context, user_id, tool_name, args)
            reply = await ai_client.chat_with_tool_result(
                history, text, tool_name, args, tool_result
            )
        else:
            reply = first["text"]

        if not reply:
            reply = uz.AI_UNAVAILABLE_MSG

        await add_message(pool, conv["id"], "model", reply)
    except GeminiError:
        logger.warning("Gemini error for user %s", user_id)
        await update.message.reply_text(uz.AI_UNAVAILABLE_MSG, reply_markup=build_action_panel())
        return
    except Exception:
        logger.exception("Unexpected error in ai_chat for user %s", user_id)
        await update.message.reply_text(uz.GENERIC_ERROR_MSG, reply_markup=build_action_panel())
        return

    await update.message.reply_text(reply, reply_markup=build_action_panel())
    logger.debug("Replied to user %s in conversation %s", user_id, conv["id"])
