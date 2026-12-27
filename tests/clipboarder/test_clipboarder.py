from rofyk.clipboarder.clipboarder import Clipboarder
from rofyk.clipboarder.wlclip import WlLegacyClipboarder


def test_best_option_finds_legacy_by_name():
    assert isinstance(Clipboarder.best_option("wl-copy-legacy"), WlLegacyClipboarder)


def test_legacy_is_never_picked_automatically():
    assert WlLegacyClipboarder.supported() is False
    assert not isinstance(Clipboarder.best_option(None), WlLegacyClipboarder)
