import dataclasses

import pytest

from rofyk.models.action import CANCEL, DEFAULT, Action
from rofyk.models.entry import Entry
from tests.fakes import FakeClipboarder, FakeNotifier, FakeTyper, FakeYkman


def test_copy_action_clears_clipboard_afterwards(make_rofyk):
    clipboarder = FakeClipboarder()
    rofyk = make_rofyk(Action.COPY, clear=10, clipboarder=clipboarder)

    rofyk.main()

    assert clipboarder.copied == ["123456"]
    assert clipboarder.cleared_with == [10]


def test_copy_action_passes_clear_zero_through(make_rofyk):
    clipboarder = FakeClipboarder()
    rofyk = make_rofyk(Action.COPY, clear=0, clipboarder=clipboarder)

    rofyk.main()

    assert clipboarder.cleared_with == [0]


def test_copy_action_notifies_with_account_name(make_rofyk):
    notifier = FakeNotifier()
    rofyk = make_rofyk(Action.COPY, notifier=notifier)

    rofyk.main()

    assert notifier.notified == ["TOTP for Example:alice copied to clipboard"]


def test_copy_notification_omits_empty_username(make_rofyk):
    notifier = FakeNotifier()
    rofyk = make_rofyk(Action.COPY, selector_result=(Entry("Example"), DEFAULT()), notifier=notifier)

    rofyk.main()

    assert notifier.notified == ["TOTP for Example copied to clipboard"]


def test_copy_notification_is_sent_before_clipboard_is_cleared(make_rofyk):
    calls = []

    class LoggingClipboarder(FakeClipboarder):
        def copy_to_clipboard(self, characters: str) -> None:
            calls.append("copy")
            super().copy_to_clipboard(characters)

        def clear_clipboard_after(self, clear: int) -> None:
            calls.append("clear")
            super().clear_clipboard_after(clear)

    class LoggingNotifier(FakeNotifier):
        def notify(self, message: str) -> None:
            calls.append("notify")
            super().notify(message)

    rofyk = make_rofyk(
        Action.COPY,
        clear=10,
        clipboarder=LoggingClipboarder(),
        notifier=LoggingNotifier(),
    )

    rofyk.main()

    assert calls == ["copy", "notify", "clear"]


def test_type_action_does_not_touch_clipboard(make_rofyk):
    clipboarder = FakeClipboarder()
    typer = FakeTyper()
    notifier = FakeNotifier()
    rofyk = make_rofyk(Action.TYPE, clipboarder=clipboarder, typer=typer, notifier=notifier)

    rofyk.main()

    assert clipboarder.copied == []
    assert clipboarder.cleared_with == []
    assert typer.typed == ["123456"]
    assert notifier.notified == []


def test_print_action_prints_totp(make_rofyk, capsys):
    rofyk = make_rofyk(Action.PRINT)

    rofyk.main()

    assert capsys.readouterr().out.strip() == "123456"


def test_default_marker_keeps_configured_action(make_rofyk):
    clipboarder = FakeClipboarder()
    typer = FakeTyper()
    rofyk = make_rofyk(
        Action.TYPE,
        selector_result=(Entry("Example", "alice"), DEFAULT()),
        clipboarder=clipboarder,
        typer=typer,
    )

    rofyk.main()

    assert typer.typed == ["123456"]
    assert clipboarder.copied == []


def test_selector_action_overrides_configured_action(make_rofyk):
    clipboarder = FakeClipboarder()
    typer = FakeTyper()
    rofyk = make_rofyk(
        Action.TYPE,
        selector_result=(Entry("Example", "alice"), Action.COPY),
        clipboarder=clipboarder,
        typer=typer,
    )

    rofyk.main()

    assert clipboarder.copied == ["123456"]
    assert typer.typed == []


def test_cancel_does_nothing(make_rofyk):
    clipboarder = FakeClipboarder()
    typer = FakeTyper()
    notifier = FakeNotifier()
    rofyk = make_rofyk(Action.TYPE, selector_result=CANCEL(), clipboarder=clipboarder, typer=typer, notifier=notifier)

    rofyk.main()

    assert typer.typed == []
    assert clipboarder.copied == []
    assert notifier.notified == []


def test_selector_entry_is_fetched_verbatim(make_rofyk):
    ykman = FakeYkman()
    rofyk = make_rofyk(Action.PRINT)
    rofyk.ykman = ykman

    rofyk.main()

    assert ykman.fetched == [Entry("Example", "alice", "12345678")]


def test_default_marker_is_a_frozen_sentinel():
    marker = DEFAULT()

    assert marker == DEFAULT()
    with pytest.raises(dataclasses.FrozenInstanceError):
        setattr(marker, "foo", "bar")
