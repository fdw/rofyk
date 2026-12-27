from .argument_parsing import parse_arguments
from .cache import Cache
from .clipboarder.clipboarder import Clipboarder
from .models.action import CANCEL, DEFAULT, Action
from .models.entry import Entry
from .notifier.notifier import Notifier
from .selector.selector import Selector
from .typer.typer import Typer
from .ykman import Ykman


class Rofyk(object):
    def __init__(self) -> None:
        self.args = parse_arguments()
        self.notifier = Notifier.best_option(self.args.use_notify_send)
        self.ykman = Ykman(self.notifier)
        self.selector = Selector.best_option(self.args.selector)
        self.typer = Typer.best_option(self.args.typer)
        self.clipboarder = Clipboarder.best_option(self.args.clipboarder)
        self.active_window = self.typer.get_active_window()

    def main(self) -> None:
        entries = self.ykman.list_entries(self.args.yubikey)

        if self.args.use_cache:
            cache = Cache()
            entries = cache.sorted(entries)

        result = self.selector.show_selection(
            entries,
            self.args.prompt,
            self.args.parsed_keybindings,
            self.args.selector_args,
        )

        if isinstance(result, CANCEL):
            return

        (selected_entry, selected_action) = result

        totp = self.ykman.fetch_totp(selected_entry)

        if self.args.use_cache:
            cache.update(selected_entry)

        if not isinstance(selected_action, DEFAULT):
            self.args.action = selected_action

        self.__execute_action(selected_entry, totp)

    def __execute_action(self, entry: Entry, totp: str) -> None:
        if self.args.action == Action.TYPE:
            self.typer.type_characters(totp, self.args.key_delay, self.active_window)
        elif self.args.action == Action.COPY:
            self.clipboarder.copy_to_clipboard(totp)

            self.notifier.notify(f"TOTP for {entry.account_name} copied to clipboard")

            self.clipboarder.clear_clipboard_after(self.args.clear)
        elif self.args.action == Action.PRINT:
            print(totp)
