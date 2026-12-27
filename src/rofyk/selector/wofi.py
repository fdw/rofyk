from subprocess import run

from ..abstractionhelper import is_installed, is_wayland
from ..models.action import CANCEL, DEFAULT, Action
from ..models.entry import Entry
from ..models.keybinding import Keybinding
from .selector import Selector


class Wofi(Selector):
    @staticmethod
    def supported() -> bool:
        return is_wayland() and is_installed("wofi")

    @staticmethod
    def name() -> str:
        return "wofi"

    def show_selection(
        self,
        entries: list[Entry],
        prompt: str,
        keybindings: list[Keybinding],
        additional_args: list[str],
    ) -> CANCEL | tuple[Entry, Action | DEFAULT]:
        formatted_entries = self._default_format(entries)
        wofi = run(
            ["wofi", "--dmenu", "-p", prompt, *additional_args],
            input="\n".join(formatted_entries),
            capture_output=True,
            encoding="utf-8",
        )

        if wofi.returncode == 0:
            return self._find_entry_from_list(entries, formatted_entries, wofi.stdout), DEFAULT()
        else:
            return CANCEL()
