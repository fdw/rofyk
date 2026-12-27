import pytest

from rofyk.clipboarder.clipboarder import Clipboarder
from rofyk.clipboarder.noop import NoopClipboarder
from rofyk.clipboarder.wlclip import WlClipboarder, WlLegacyClipboarder


def test_best_option_finds_legacy_by_name():
    assert isinstance(Clipboarder.best_option("wl-copy-legacy"), WlLegacyClipboarder)


def test_legacy_is_never_picked_automatically():
    assert WlLegacyClipboarder.supported() is False
    assert not isinstance(Clipboarder.best_option(None), WlLegacyClipboarder)


def test_wl_copy_uses_sensitive(wlclip_run):
    WlClipboarder().copy_to_clipboard("123456")

    assert wlclip_run.calls == [["wl-copy", "--sensitive"]]


def test_wl_copy_failure_prints_hint_and_exits(wlclip_run, capsys):
    wlclip_run.returncode = 1

    with pytest.raises(SystemExit) as excinfo:
        WlClipboarder().copy_to_clipboard("123456")

    assert excinfo.value.code == 1
    stderr = capsys.readouterr().err
    assert "--sensitive" in stderr
    assert "wl-copy-legacy" in stderr


def test_legacy_wl_copy_uses_no_extra_arguments(wlclip_run):
    WlLegacyClipboarder().copy_to_clipboard("123456")

    assert wlclip_run.calls == [["wl-copy"]]


def test_clear_after_clears_unchanged_clipboard(wlclip_run, fake_sleep):
    wlclip_run.clipboard_content = "123456"
    clipboarder = WlClipboarder()

    clipboarder.copy_to_clipboard("123456")
    clipboarder.clear_clipboard_after(10)

    assert fake_sleep == [10]
    assert ["wl-copy", "--clear"] in wlclip_run.calls


def test_clear_after_keeps_overwritten_clipboard(wlclip_run, fake_sleep):
    wlclip_run.clipboard_content = "something else"
    clipboarder = WlClipboarder()

    clipboarder.copy_to_clipboard("123456")
    clipboarder.clear_clipboard_after(10)

    assert ["wl-copy", "--clear"] not in wlclip_run.calls


def test_clear_after_zero_never_clears(wlclip_run):
    wlclip_run.clipboard_content = "123456"
    clipboarder = WlClipboarder()

    clipboarder.copy_to_clipboard("123456")
    clipboarder.clear_clipboard_after(0)

    assert wlclip_run.calls == [["wl-copy", "--sensitive"]]


def test_legacy_clear_after_uses_last_copied_value(wlclip_run, fake_sleep):
    wlclip_run.clipboard_content = "654321"
    clipboarder = WlLegacyClipboarder()

    clipboarder.copy_to_clipboard("654321")
    clipboarder.clear_clipboard_after(5)

    assert wlclip_run.calls == [["wl-copy"], ["wl-paste"], ["wl-copy", "--clear"]]


def test_noop_is_last_resort():
    assert isinstance(Clipboarder.best_option("noop"), NoopClipboarder)
