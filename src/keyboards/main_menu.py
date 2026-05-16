from telegram import KeyboardButton, ReplyKeyboardMarkup

from src.locales import uz


def build_reply_keyboard() -> ReplyKeyboardMarkup:
    """Persistent reply keyboard shown near the input area.

    Always-visible quick actions. Pressing a button sends the button's
    text as a regular message — the bot routes it in ai_chat_handler.
    """
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(uz.BTN_CALENDAR), KeyboardButton(uz.BTN_GMAIL)],
            [KeyboardButton(uz.BTN_DRIVE), KeyboardButton(uz.BTN_GOOGLE_LINK)],
            [KeyboardButton(uz.BTN_HELP), KeyboardButton(uz.BTN_CLEAR)],
        ],
        resize_keyboard=True,
        is_persistent=True,
        input_field_placeholder="Xabar yozing yoki tugmani bosing...",
    )


# Set of button texts the bot should route to specific handlers instead of AI.
BUTTON_LABELS = {
    uz.BTN_CALENDAR,
    uz.BTN_GMAIL,
    uz.BTN_DRIVE,
    uz.BTN_GOOGLE_LINK,
    uz.BTN_HELP,
    uz.BTN_CLEAR,
}
