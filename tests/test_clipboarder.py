import pytest

from rofyk.clipboarder.clipboarder import Clipboarder
from rofyk.clipboarder.noop import NoopClipboarder
from rofyk.clipboarder.wlclip import WlClipboarder, WlLegacyClipboarder


class FakeResult:
    def __init__(self, returncode: int = 0, stdout: str = ""):
        self.returncode = returncode
        self.stdout = stdout


def fake_run(calls: list, clipboard_content: str = "", returncode: int = 0):
    def run(cmd, **kwargs):
        calls.append(cmd)
        if cmd[0] == "wl-paste":
            return FakeResult(0, stdout=clipboard_content)
        return FakeResult(returncode)

    return run


def test_best_option_finds_legacy_by_name():
    assert isinstance(Clipboarder.best_option("wl-copy-legacy"), WlLegacyClipboarder)


def test_legacy_is_never_picked_automatically():
    assert WlLegacyClipboarder.supported() is False
    assert not isinstance(Clipboarder.best_option(None), WlLegacyClipboarder)


def test_wl_copy_uses_sensitive(monkeypatch):
    calls = []
    monkeypatch.setattr("rofyk.clipboarder.wlclip.run", fake_run(calls))

    WlClipboarder().copy_to_clipboard("123456")

    assert calls == [["wl-copy", "--sensitive"]]


def test_wl_copy_failure_prints_hint_and_exits(monkeypatch, capsys):
    monkeypatch.setattr("rofyk.clipboarder.wlclip.run", fake_run([], returncode=1))

    with pytest.raises(SystemExit) as excinfo:
        WlClipboarder().copy_to_clipboard("123456")

    assert excinfo.value.code == 1
    stderr = capsys.readouterr().err
    assert "--sensitive" in stderr
    assert "wl-copy-legacy" in stderr


def test_legacy_wl_copy_uses_no_extra_arguments(monkeypatch):
    calls = []
    monkeypatch.setattr("rofyk.clipboarder.wlclip.run", fake_run(calls))

    WlLegacyClipboarder().copy_to_clipboard("123456")

    assert calls == [["wl-copy"]]


def test_clear_after_clears_unchanged_clipboard(monkeypatch):
    calls = []
    sleeps = []
    monkeypatch.setattr("rofyk.clipboarder.wlclip.run", fake_run(calls, clipboard_content="123456"))
    monkeypatch.setattr("time.sleep", lambda seconds: sleeps.append(seconds))
    clipboarder = WlClipboarder()

    clipboarder.copy_to_clipboard("123456")
    clipboarder.clear_clipboard_after(10)

    assert sleeps == [10]
    assert ["wl-copy", "--clear"] in calls


def test_clear_after_keeps_overwritten_clipboard(monkeypatch):
    calls = []
    monkeypatch.setattr("rofyk.clipboarder.wlclip.run", fake_run(calls, clipboard_content="something else"))
    monkeypatch.setattr("time.sleep", lambda seconds: None)
    clipboarder = WlClipboarder()

    clipboarder.copy_to_clipboard("123456")
    clipboarder.clear_clipboard_after(10)

    assert ["wl-copy", "--clear"] not in calls


def test_clear_after_zero_never_clears(monkeypatch):
    calls = []
    monkeypatch.setattr("rofyk.clipboarder.wlclip.run", fake_run(calls, clipboard_content="123456"))
    clipboarder = WlClipboarder()

    clipboarder.copy_to_clipboard("123456")
    clipboarder.clear_clipboard_after(0)

    assert calls == [["wl-copy", "--sensitive"]]


def test_legacy_clear_after_uses_last_copied_value(monkeypatch):
    calls = []
    monkeypatch.setattr("rofyk.clipboarder.wlclip.run", fake_run(calls, clipboard_content="654321"))
    monkeypatch.setattr("time.sleep", lambda seconds: None)
    clipboarder = WlLegacyClipboarder()

    clipboarder.copy_to_clipboard("654321")
    clipboarder.clear_clipboard_after(5)

    assert calls == [["wl-copy"], ["wl-paste"], ["wl-copy", "--clear"]]


def test_noop_is_last_resort():
    assert isinstance(Clipboarder.best_option("noop"), NoopClipboarder)
