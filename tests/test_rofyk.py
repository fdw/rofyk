import argparse
import dataclasses

import pytest

from rofyk.clipboarder.clipboarder import Clipboarder
from rofyk.models.action import CANCEL, DEFAULT, Action
from rofyk.models.entry import Entry
from rofyk.models.keybinding import Keybinding
from rofyk.notifier.notifier import Notifier
from rofyk.rofyk import Rofyk
from rofyk.selector.selector import Selector
from rofyk.typer.typer import Key, Typer
from rofyk.ykman import Ykman


class StubClipboarder(Clipboarder):
    def __init__(self):
        self.copied = []
        self.cleared_with = []

    @staticmethod
    def supported() -> bool:
        return True

    @staticmethod
    def name() -> str:
        return "stub-clipboarder"

    def copy_to_clipboard(self, characters: str) -> None:
        self.copied.append(characters)

    def clear_clipboard_after(self, clear: int) -> None:
        self.cleared_with.append(clear)


class StubTyper(Typer):
    def __init__(self):
        self.typed = []

    @staticmethod
    def supported() -> bool:
        return True

    @staticmethod
    def name() -> str:
        return "stub-typer"

    def get_active_window(self) -> str:
        return "0x1"

    def type_characters(self, characters: str, key_delay: int, active_window: str) -> None:
        self.typed.append(characters)

    def press_key(self, key: Key) -> None:
        pass


class StubSelector(Selector):
    def __init__(self, result: "CANCEL | tuple[Entry, Action | DEFAULT]"):
        self.result = result

    @staticmethod
    def supported() -> bool:
        return True

    @staticmethod
    def name() -> str:
        return "stub-selector"

    def show_selection(
        self,
        entries: list[Entry],
        prompt: str,
        keybindings: list[Keybinding],
        additional_args: list[str],
    ) -> "CANCEL | tuple[Entry, Action | DEFAULT]":
        return self.result


class StubNotifier(Notifier):
    def __init__(self):
        self.notified = []

    def notify(self, message: str) -> None:
        self.notified.append(message)


class StubYkman(Ykman):
    def __init__(self):
        self.fetched = []

    def list_entries(self, yubikeys: list[str] = []) -> list[Entry]:
        return [Entry("Example", "alice", "12345678")]

    def fetch_totp(self, entry: Entry) -> str:
        self.fetched.append(entry)
        return "123456"


def build_rofyk(
    action: Action,
    clear: int = 0,
    selector_result: "CANCEL | tuple[Entry, Action | DEFAULT] | None" = None,
    clipboarder: Clipboarder | None = None,
    typer: Typer | None = None,
    notifier: Notifier | None = None,
) -> Rofyk:
    rofyk = Rofyk.__new__(Rofyk)
    rofyk.args = argparse.Namespace(
        action=action,
        clear=clear,
        key_delay=0,
        use_cache=False,
        prompt="prompt",
        parsed_keybindings=[],
        selector_args=[],
        yubikey=None,
    )
    rofyk.active_window = "0x1"
    rofyk.clipboarder = clipboarder if clipboarder is not None else StubClipboarder()
    rofyk.typer = typer if typer is not None else StubTyper()
    rofyk.notifier = notifier if notifier is not None else StubNotifier()
    rofyk.ykman = StubYkman()
    if selector_result is None:
        selector_result = (Entry("Example", "alice", "12345678"), DEFAULT())
    rofyk.selector = StubSelector(selector_result)
    return rofyk


def test_copy_action_clears_clipboard_afterwards():
    clipboarder = StubClipboarder()
    rofyk = build_rofyk(Action.COPY, clear=10, clipboarder=clipboarder)

    rofyk.main()

    assert clipboarder.copied == ["123456"]
    assert clipboarder.cleared_with == [10]


def test_copy_action_passes_clear_zero_through():
    clipboarder = StubClipboarder()
    rofyk = build_rofyk(Action.COPY, clear=0, clipboarder=clipboarder)

    rofyk.main()

    assert clipboarder.cleared_with == [0]


def test_copy_action_notifies_with_account_name():
    notifier = StubNotifier()
    rofyk = build_rofyk(Action.COPY, notifier=notifier)

    rofyk.main()

    assert notifier.notified == ["TOTP for Example:alice copied to clipboard"]


def test_copy_notification_omits_empty_username():
    notifier = StubNotifier()
    rofyk = build_rofyk(Action.COPY, selector_result=(Entry("Example"), DEFAULT()), notifier=notifier)

    rofyk.main()

    assert notifier.notified == ["TOTP for Example copied to clipboard"]


def test_copy_notification_is_sent_before_clipboard_is_cleared():
    calls = []

    class LoggingClipboarder(StubClipboarder):
        def copy_to_clipboard(self, characters: str) -> None:
            calls.append("copy")

        def clear_clipboard_after(self, clear: int) -> None:
            calls.append("clear")

    class LoggingNotifier(StubNotifier):
        def notify(self, message: str) -> None:
            calls.append("notify")

    rofyk = build_rofyk(
        Action.COPY,
        clear=10,
        clipboarder=LoggingClipboarder(),
        notifier=LoggingNotifier(),
    )

    rofyk.main()

    assert calls == ["copy", "notify", "clear"]


def test_type_action_does_not_touch_clipboard():
    clipboarder = StubClipboarder()
    typer = StubTyper()
    notifier = StubNotifier()
    rofyk = build_rofyk(Action.TYPE, clipboarder=clipboarder, typer=typer, notifier=notifier)

    rofyk.main()

    assert clipboarder.copied == []
    assert clipboarder.cleared_with == []
    assert typer.typed == ["123456"]
    assert notifier.notified == []


def test_print_action_prints_totp(capsys):
    rofyk = build_rofyk(Action.PRINT)

    rofyk.main()

    assert capsys.readouterr().out.strip() == "123456"


def test_default_marker_keeps_configured_action():
    clipboarder = StubClipboarder()
    typer = StubTyper()
    rofyk = build_rofyk(
        Action.TYPE,
        selector_result=(Entry("Example", "alice"), DEFAULT()),
        clipboarder=clipboarder,
        typer=typer,
    )

    rofyk.main()

    assert typer.typed == ["123456"]
    assert clipboarder.copied == []


def test_selector_action_overrides_configured_action():
    clipboarder = StubClipboarder()
    typer = StubTyper()
    rofyk = build_rofyk(
        Action.TYPE,
        selector_result=(Entry("Example", "alice"), Action.COPY),
        clipboarder=clipboarder,
        typer=typer,
    )

    rofyk.main()

    assert clipboarder.copied == ["123456"]
    assert typer.typed == []


def test_cancel_does_nothing():
    clipboarder = StubClipboarder()
    typer = StubTyper()
    notifier = StubNotifier()
    rofyk = build_rofyk(Action.TYPE, selector_result=CANCEL(), clipboarder=clipboarder, typer=typer, notifier=notifier)

    rofyk.main()

    assert typer.typed == []
    assert clipboarder.copied == []
    assert notifier.notified == []


def test_selector_entry_is_fetched_verbatim():
    ykman = StubYkman()
    rofyk = build_rofyk(Action.PRINT)
    rofyk.ykman = ykman

    rofyk.main()

    assert ykman.fetched == [Entry("Example", "alice", "12345678")]


def test_default_marker_is_a_frozen_sentinel():
    marker = DEFAULT()

    assert marker == DEFAULT()
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(marker, "foo", "bar")
