from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from src.locales import uz


def build_main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton(uz.BTN_AI_CHAT, callback_data="stub:ai")],
            [InlineKeyboardButton(uz.BTN_VOICE, callback_data="stub:voice")],
            [
                InlineKeyboardButton(uz.BTN_CALENDAR, callback_data="stub:calendar"),
                InlineKeyboardButton(uz.BTN_GMAIL, callback_data="stub:gmail"),
            ],
            [
                InlineKeyboardButton(uz.BTN_DRIVE, callback_data="stub:drive"),
                InlineKeyboardButton(uz.BTN_SETTINGS, callback_data="menu:settings"),
            ],
            [InlineKeyboardButton(uz.BTN_HELP, callback_data="menu:help")],
        ]
    )


def build_back_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([[InlineKeyboardButton(uz.BTN_BACK, callback_data="menu:main")]])
