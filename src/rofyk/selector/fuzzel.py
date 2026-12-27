from subprocess import run

from ..abstractionhelper import is_installed, is_wayland
from ..models.action import CANCEL, DEFAULT, Action
from ..models.entry import Entry
from ..models.keybinding import Keybinding
from .selector import Selector


class Fuzzel(Selector):
    @staticmethod
    def supported() -> bool:
        return is_wayland() and is_installed("fuzzel")

    @staticmethod
    def name() -> str:
        return "fuzzel"

    def show_selection(
        self,
        entries: list[Entry],
        prompt: str,
        keybindings: list[Keybinding],
        additional_args: list[str],
    ) -> CANCEL | tuple[Entry, Action | DEFAULT]:
        formatted_entries = self._default_format(entries)
        parameters = ["fuzzel", "--dmenu", "--index", "-p", prompt]
        for index, keybinding in enumerate(keybindings):
            shortcut = self.__translate_modifiers(keybinding.shortcut)
            parameters.append(f"--override=key-bindings.custom-{index + 1}={shortcut}")
        parameters.extend(additional_args)

        fuzzel = run(
            parameters,
            input="\n".join(formatted_entries),
            capture_output=True,
            encoding="utf-8",
        )

        if fuzzel.returncode == 1:
            return CANCEL()
        elif 10 <= fuzzel.returncode < 10 + len(keybindings):
            return_action = keybindings[fuzzel.returncode - 10].action
        else:
            return_action = DEFAULT()

        chosen_index = fuzzel.stdout.strip()
        if not chosen_index:
            return CANCEL()

        return entries[int(chosen_index)], return_action

    @staticmethod
    def __translate_modifiers(shortcut: str) -> str:
        return "+".join("Mod1" if token == "Alt" else token for token in shortcut.split("+"))
