import re
from subprocess import run

from ..abstractionhelper import is_installed
from ..models.action import CANCEL, DEFAULT, Action
from ..models.entry import Entry
from ..models.keybinding import Keybinding
from .selector import Selector


class Rofi(Selector):
    @staticmethod
    def supported() -> bool:
        return is_installed("rofi")

    @staticmethod
    def name() -> str:
        return "rofi"

    def show_selection(
        self,
        entries: list[Entry],
        prompt: str,
        keybindings: list[Keybinding],
        additional_args: list[str],
    ) -> CANCEL | tuple[Entry, Action | DEFAULT]:
        parameters = [
            "rofi",
            "-markup-rows",
            "-dmenu",
            "-i",
            "-sort",
            "-p",
            prompt,
            *additional_args,
        ]

        rofi = run(
            parameters,
            input="\n".join(self.__format_entries(entries)),
            capture_output=True,
            encoding="utf-8",
        )

        if rofi.returncode == 1:
            return CANCEL()
        elif rofi.returncode >= 10:
            keybinding = keybindings[(rofi.returncode - 10)]
            return_action = keybinding.action
        else:
            return_action = DEFAULT()

        return self.__parse_formatted_string(rofi.stdout), return_action

    def __format_entries(self, entries: list[Entry]) -> list[str]:
        max_width = self._calculate_max_width(entries)
        return [f"<b>{it.name}</b>{self._justify(it, max_width)}  {it.username}" for it in entries]

    def __parse_formatted_string(self, formatted_string: str) -> Entry:
        match = re.compile("<b>(?P<name>.*?) *</b>(?P<username>.*)").search(formatted_string)
        assert match is not None

        return Entry(match.group("name"), match.group("username").strip())
