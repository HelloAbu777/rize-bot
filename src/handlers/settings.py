import logging

from telegram import Update
from telegram.ext import ContextTypes

from src.database.users import get_user
from src.keyboards.main_menu import build_reply_keyboard
from src.locales import uz

logger = logging.getLogger(__name__)


async def settings_command_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    pool = context.bot_data["db_pool"]
    user = await get_user(pool, update.effective_user.id)

    if user is None:
        await update.message.reply_text("/start bosing")
        return

    full_name = user["first_name"] or ""
    if user["last_name"]:
        full_name = f"{full_name} {user['last_name']}".strip()

    username_display = f"@{user['username']}" if user["username"] else uz.USERNAME_NONE

    await update.message.reply_text(
        uz.SETTINGS_MSG.format(
            telegram_id=user["telegram_id"],
            full_name=full_name or "—",
            username_display=username_display,
            created_at=user["created_at"].strftime("%Y-%m-%d"),
        ),
        reply_markup=build_reply_keyboard(),
    )
    logger.debug("User %s opened settings", user["telegram_id"])
