from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from src.locales import uz


def build_action_panel() -> InlineKeyboardMarkup:
    """Action panel shown under every AI response."""
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(uz.BTN_CALENDAR, callback_data="stub:calendar"),
                InlineKeyboardButton(uz.BTN_GMAIL, callback_data="stub:gmail"),
            ],
            [
                InlineKeyboardButton(uz.BTN_DRIVE, callback_data="stub:drive"),
                InlineKeyboardButton(uz.BTN_GOOGLE_LINK, callback_data="stub:google_link"),
            ],
            [
                InlineKeyboardButton(uz.BTN_HELP, callback_data="menu:help"),
                InlineKeyboardButton(uz.BTN_CLEAR, callback_data="clear:confirm"),
            ],
        ]
    )
