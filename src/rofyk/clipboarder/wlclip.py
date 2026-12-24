import sys
import time
from subprocess import run

from ..abstractionhelper import is_installed, is_wayland
from .clipboarder import Clipboarder


class WlClipboarder(Clipboarder):
    _last_copied_characters: str | None

    @staticmethod
    def supported() -> bool:
        return is_wayland() and is_installed("wl-copy")

    @staticmethod
    def name() -> str:
        return "wl-copy"

    def copy_to_clipboard(self, characters: str) -> None:
        result = run(["wl-copy", "--sensitive"], input=characters, encoding="utf-8")

        if result.returncode != 0:
            print(
                "Could not copy to the clipboard. If your version of wl-clipboard is older than 2.3.0, it "
                "doesn't know the '--sensitive' option. Please update wl-clipboard, or start rofyk with "
                "'--clipboarder wl-copy-legacy' to copy without it.",
                file=sys.stderr,
            )
            raise SystemExit(result.returncode)

        self._last_copied_characters = characters

    def clear_clipboard_after(self, clear: int) -> None:
        if clear > 0:
            time.sleep(clear)

            if self.__fetch_clipboard_content() == self._last_copied_characters:
                run(["wl-copy", "--clear"])
                self._last_copied_characters = None

    def __fetch_clipboard_content(self) -> str:
        return run(["wl-paste"], capture_output=True, encoding="utf-8").stdout


class WlLegacyClipboarder(WlClipboarder):
    """Copies without '--sensitive', for wl-clipboard versions older than 2.3.0."""

    @staticmethod
    def supported() -> bool:
        return False

    @staticmethod
    def name() -> str:
        return "wl-copy-legacy"

    def copy_to_clipboard(self, characters: str) -> None:
        run(["wl-copy"], input=characters, encoding="utf-8")

        self._last_copied_characters = characters
