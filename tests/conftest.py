import argparse

import pytest

from rofyk.clipboarder.clipboarder import Clipboarder
from rofyk.models.action import CANCEL, DEFAULT, Action
from rofyk.models.entry import Entry
from rofyk.notifier.notifier import Notifier
from rofyk.rofyk import Rofyk
from rofyk.typer.typer import Typer
from tests.fakes import (
    FakeClipboarder,
    FakeNotifier,
    FakeRun,
    FakeSelector,
    FakeTyper,
    FakeYkman,
    YkmanScript,
)


@pytest.fixture
def make_rofyk():
    """Factory for a fully wired Rofyk built on fakes."""

    def factory(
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
        rofyk.clipboarder = clipboarder if clipboarder is not None else FakeClipboarder()
        rofyk.typer = typer if typer is not None else FakeTyper()
        rofyk.notifier = notifier if notifier is not None else FakeNotifier()
        rofyk.ykman = FakeYkman()
        if selector_result is None:
            selector_result = (Entry("Example", "alice", "12345678"), DEFAULT())
        rofyk.selector = FakeSelector(selector_result)
        return rofyk

    return factory


@pytest.fixture
def entries() -> list[Entry]:
    """The standard selection presented to a selector."""
    return [Entry("Example", "alice", "12345678"), Entry("Other", "bob", "87654321")]


@pytest.fixture
def ykman_run(monkeypatch) -> YkmanScript:
    """Replaces subprocess.run in rofyk.ykman with a recording fake."""
    script = YkmanScript()
    monkeypatch.setattr("rofyk.ykman.run", script)
    return script


@pytest.fixture
def ykman_popen(monkeypatch) -> YkmanScript:
    """Replaces subprocess.Popen in rofyk.ykman with a recording fake."""
    script = YkmanScript()
    monkeypatch.setattr("rofyk.ykman.Popen", script)
    return script


@pytest.fixture
def wlclip_run(monkeypatch) -> FakeRun:
    """Replaces subprocess.run in rofyk.clipboarder.wlclip with a recording fake."""
    run = FakeRun()
    monkeypatch.setattr("rofyk.clipboarder.wlclip.run", run)
    return run


@pytest.fixture
def notify_send_run(monkeypatch) -> FakeRun:
    """Replaces subprocess.run in rofyk.notifier.notify_send with a recording fake."""
    run = FakeRun()
    monkeypatch.setattr("rofyk.notifier.notify_send.run", run)
    return run


@pytest.fixture
def rofi_run(monkeypatch) -> FakeRun:
    """Replaces subprocess.run in rofyk.selector.rofi with a recording fake."""
    run = FakeRun()
    monkeypatch.setattr("rofyk.selector.rofi.run", run)
    return run


@pytest.fixture
def fuzzel_run(monkeypatch) -> FakeRun:
    """Replaces subprocess.run in rofyk.selector.fuzzel with a recording fake."""
    run = FakeRun()
    monkeypatch.setattr("rofyk.selector.fuzzel.run", run)
    return run


@pytest.fixture
def fake_sleep(monkeypatch) -> list:
    """Replaces time.sleep with a recorder; assert on the returned list."""
    sleeps = []
    monkeypatch.setattr("time.sleep", lambda seconds: sleeps.append(seconds))
    return sleeps
