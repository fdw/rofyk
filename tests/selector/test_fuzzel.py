from rofyk.models.action import CANCEL, DEFAULT, Action
from rofyk.models.keybinding import Keybinding
from rofyk.selector.fuzzel import Fuzzel


def test_registers_custom_keybindings_translating_alt_to_mod1(fuzzel_run, entries):
    keybindings = [Keybinding("Alt+t", Action.TYPE), Keybinding("Alt+Shift+p", Action.PRINT)]

    Fuzzel().show_selection(entries, "prompt", keybindings, [])

    assert fuzzel_run.calls == [
        [
            "fuzzel",
            "--dmenu",
            "--index",
            "-p",
            "prompt",
            "--override=key-bindings.custom-1=Mod1+t",
            "--override=key-bindings.custom-2=Mod1+Shift+p",
        ]
    ]


def test_enter_performs_the_default_action(fuzzel_run, entries):
    fuzzel_run.stdout = "1\n"

    result = Fuzzel().show_selection(entries, "prompt", [Keybinding("Alt+t", Action.TYPE)], [])

    assert result == (entries[1], DEFAULT())


def test_custom_keybinding_performs_its_bound_action(fuzzel_run, entries):
    fuzzel_run.returncode = 11
    fuzzel_run.stdout = "1"

    keybindings = [Keybinding("Alt+t", Action.TYPE), Keybinding("Alt+c", Action.COPY)]
    result = Fuzzel().show_selection(entries, "prompt", keybindings, [])

    assert result == (entries[1], Action.COPY)


def test_dismissal_cancels(fuzzel_run, entries):
    fuzzel_run.returncode = 1

    result = Fuzzel().show_selection(entries, "prompt", [Keybinding("Alt+t", Action.TYPE)], [])

    assert isinstance(result, CANCEL)


def test_custom_keybinding_without_highlighted_row_cancels(fuzzel_run, entries):
    fuzzel_run.returncode = 11
    fuzzel_run.stdout = ""

    keybindings = [Keybinding("Alt+t", Action.TYPE), Keybinding("Alt+c", Action.COPY)]
    result = Fuzzel().show_selection(entries, "prompt", keybindings, [])

    assert isinstance(result, CANCEL)


def test_custom_binding_registered_outside_of_rofyk_cancels(fuzzel_run, entries):
    fuzzel_run.returncode = 12
    fuzzel_run.stdout = ""

    keybindings = [Keybinding("Alt+t", Action.TYPE), Keybinding("Alt+Shift+p", Action.PRINT)]
    result = Fuzzel().show_selection(entries, "prompt", keybindings, [])

    assert isinstance(result, CANCEL)
