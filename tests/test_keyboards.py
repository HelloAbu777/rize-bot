from src.keyboards.confirm import build_clear_confirm
from src.keyboards.main_menu import build_action_panel


def test_action_panel_has_six_buttons():
    kb = build_action_panel()
    all_buttons = [btn for row in kb.inline_keyboard for btn in row]
    assert len(all_buttons) == 6


def test_action_panel_layout():
    kb = build_action_panel()
    rows = kb.inline_keyboard
    assert len(rows) == 3
    for row in rows:
        assert len(row) == 2


def test_action_panel_callback_data():
    kb = build_action_panel()
    callbacks = [btn.callback_data for row in kb.inline_keyboard for btn in row]
    assert callbacks == [
        "stub:calendar",
        "stub:gmail",
        "stub:drive",
        "stub:google_link",
        "menu:help",
        "clear:confirm",
    ]


def test_clear_confirm_keyboard():
    kb = build_clear_confirm()
    assert len(kb.inline_keyboard) == 1
    assert len(kb.inline_keyboard[0]) == 2
    assert kb.inline_keyboard[0][0].callback_data == "clear:yes"
    assert kb.inline_keyboard[0][1].callback_data == "clear:no"
