from rofyk.models.action import CANCEL, DEFAULT, Action
from rofyk.models.keybinding import Keybinding
from rofyk.selector.rofi import Rofi


def test_registers_custom_keybindings(rofi_run, entries):
    keybindings = [Keybinding("Alt+t", Action.TYPE), Keybinding("Alt+c", Action.COPY)]

    Rofi().show_selection(entries, "prompt", keybindings, [])

    assert rofi_run.calls == [
        [
            "rofi",
            "-markup-rows",
            "-dmenu",
            "-i",
            "-sort",
            "-format",
            "i",
            "-p",
            "prompt",
            "-kb-custom-1",
            "Alt+t",
            "-kb-custom-2",
            "Alt+c",
        ]
    ]


def test_enter_performs_the_default_action(rofi_run, entries):
    rofi_run.stdout = "1\n"

    result = Rofi().show_selection(entries, "prompt", [Keybinding("Alt+t", Action.TYPE)], [])

    assert result == (entries[1], DEFAULT())


def test_custom_keybinding_performs_its_bound_action(rofi_run, entries):
    rofi_run.returncode = 11
    rofi_run.stdout = "0"

    keybindings = [Keybinding("Alt+t", Action.TYPE), Keybinding("Alt+c", Action.COPY)]
    result = Rofi().show_selection(entries, "prompt", keybindings, [])

    assert result == (entries[0], Action.COPY)


def test_dismissal_cancels(rofi_run, entries):
    rofi_run.returncode = 1

    result = Rofi().show_selection(entries, "prompt", [Keybinding("Alt+t", Action.TYPE)], [])

    assert isinstance(result, CANCEL)


def test_custom_keybinding_without_selected_row_cancels(rofi_run, entries):
    rofi_run.returncode = 10
    rofi_run.stdout = ""

    result = Rofi().show_selection(entries, "prompt", [Keybinding("Alt+t", Action.TYPE)], [])

    assert isinstance(result, CANCEL)
