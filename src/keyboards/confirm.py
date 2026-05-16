from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from src.locales import uz


def build_clear_confirm() -> InlineKeyboardMarkup:
    """Confirmation keyboard for clearing conversation history."""
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(uz.BTN_CONFIRM_YES, callback_data="clear:yes"),
                InlineKeyboardButton(uz.BTN_CONFIRM_NO, callback_data="clear:no"),
            ]
        ]
    )
