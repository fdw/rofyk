from rofyk.clipboarder.wlclip import WlClipboarder, WlLegacyClipboarder


def test_copy_uses_sensitive(wlclip_run):
    WlClipboarder().copy_to_clipboard("123456")

    assert wlclip_run.calls == [["wl-copy", "--sensitive"]]


def test_legacy_copy_uses_no_extra_arguments(wlclip_run):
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
