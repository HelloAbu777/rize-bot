from src.keyboards.main_menu import build_back_keyboard, build_main_menu


def test_main_menu_has_seven_buttons():
    kb = build_main_menu()
    all_buttons = [btn for row in kb.inline_keyboard for btn in row]
    assert len(all_buttons) == 7


def test_main_menu_layout():
    kb = build_main_menu()
    rows = kb.inline_keyboard
    assert len(rows) == 5
    assert len(rows[0]) == 1  # AI
    assert len(rows[1]) == 1  # Voice
    assert len(rows[2]) == 2  # Calendar, Gmail
    assert len(rows[3]) == 2  # Drive, Settings
    assert len(rows[4]) == 1  # Help


def test_main_menu_callback_data():
    kb = build_main_menu()
    callbacks = [btn.callback_data for row in kb.inline_keyboard for btn in row]
    assert callbacks == [
        "stub:ai",
        "stub:voice",
        "stub:calendar",
        "stub:gmail",
        "stub:drive",
        "menu:settings",
        "menu:help",
    ]


def test_back_keyboard_has_single_button():
    kb = build_back_keyboard()
    assert len(kb.inline_keyboard) == 1
    assert len(kb.inline_keyboard[0]) == 1
    assert kb.inline_keyboard[0][0].callback_data == "menu:main"
