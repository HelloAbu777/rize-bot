from telegram import ReplyKeyboardMarkup

from src.keyboards.main_menu import BUTTON_LABELS, build_reply_keyboard
from src.locales import uz


def test_reply_keyboard_is_replykeyboardmarkup():
    kb = build_reply_keyboard()
    assert isinstance(kb, ReplyKeyboardMarkup)


def test_reply_keyboard_has_six_buttons():
    kb = build_reply_keyboard()
    all_labels = [btn.text for row in kb.keyboard for btn in row]
    assert len(all_labels) == 6


def test_reply_keyboard_layout():
    kb = build_reply_keyboard()
    rows = kb.keyboard
    assert len(rows) == 3
    for row in rows:
        assert len(row) == 2


def test_reply_keyboard_is_persistent_and_resized():
    kb = build_reply_keyboard()
    assert kb.resize_keyboard is True
    assert kb.is_persistent is True


def test_button_labels_set_matches_buttons():
    assert {
        uz.BTN_CALENDAR,
        uz.BTN_GMAIL,
        uz.BTN_DRIVE,
        uz.BTN_GOOGLE_LINK,
        uz.BTN_HELP,
        uz.BTN_CLEAR,
    } == BUTTON_LABELS
