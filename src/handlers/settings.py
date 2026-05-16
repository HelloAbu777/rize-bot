import logging

from telegram import Update
from telegram.ext import ContextTypes

from src.database.users import get_user
from src.keyboards.main_menu import build_back_keyboard
from src.locales import uz

logger = logging.getLogger(__name__)


async def settings_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    pool = context.bot_data["db_pool"]
    user = await get_user(pool, update.effective_user.id)

    if user is None:
        await query.edit_message_text(uz.STALE_MENU_MSG)
        return

    full_name = user["first_name"] or ""
    if user["last_name"]:
        full_name = f"{full_name} {user['last_name']}".strip()

    username_display = f"@{user['username']}" if user["username"] else uz.USERNAME_NONE

    await query.edit_message_text(
        uz.SETTINGS_MSG.format(
            telegram_id=user["telegram_id"],
            full_name=full_name or "—",
            username_display=username_display,
            created_at=user["created_at"].strftime("%Y-%m-%d"),
        ),
        reply_markup=build_back_keyboard(),
    )
    logger.debug("User %s opened settings", user["telegram_id"])
