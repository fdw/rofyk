from collections.abc import Callable
from io import StringIO
from subprocess import CompletedProcess

from rofyk.clipboarder.clipboarder import Clipboarder
from rofyk.models.action import CANCEL, DEFAULT, Action
from rofyk.models.entry import Entry
from rofyk.models.keybinding import Keybinding
from rofyk.notifier.notifier import Notifier
from rofyk.selector.selector import Selector
from rofyk.typer.typer import Key, Typer
from rofyk.ykman import Ykman


class FakeClipboarder(Clipboarder):
    def __init__(self):
        self.copied = []
        self.cleared_with = []

    @staticmethod
    def supported() -> bool:
        return True

    @staticmethod
    def name() -> str:
        return "fake-clipboarder"

    def copy_to_clipboard(self, characters: str) -> None:
        self.copied.append(characters)

    def clear_clipboard_after(self, clear: int) -> None:
        self.cleared_with.append(clear)


class FakeTyper(Typer):
    def __init__(self):
        self.typed = []

    @staticmethod
    def supported() -> bool:
        return True

    @staticmethod
    def name() -> str:
        return "fake-typer"

    def get_active_window(self) -> str:
        return "0x1"

    def type_characters(self, characters: str, key_delay: int, active_window: str) -> None:
        self.typed.append(characters)

    def press_key(self, key: Key) -> None:
        pass


class FakeSelector(Selector):
    def __init__(self, result: "CANCEL | tuple[Entry, Action | DEFAULT]"):
        self.result = result

    @staticmethod
    def supported() -> bool:
        return True

    @staticmethod
    def name() -> str:
        return "fake-selector"

    def show_selection(
        self,
        entries: list[Entry],
        prompt: str,
        keybindings: list[Keybinding],
        additional_args: list[str],
    ) -> "CANCEL | tuple[Entry, Action | DEFAULT]":
        return self.result


class FakeNotifier(Notifier):
    def __init__(self):
        self.notified = []

    def notify(self, message: str) -> None:
        self.notified.append(message)


class FakeYkman(Ykman):
    def __init__(self):
        self.fetched = []

    def list_entries(self, yubikeys: list[str] = []) -> list[Entry]:
        return [Entry("Example", "alice", "12345678")]

    def fetch_totp(self, entry: Entry) -> str:
        self.fetched.append(entry)
        return "123456"


class YkmanScript:
    """Stands in for the ykman CLI: records every call and answers through a handler."""

    def __init__(self, handler: Callable[[list], object] | None = None):
        self.handler = handler
        self.commands = []

    def __call__(self, command, **kwargs):
        self.commands.append(list(command))
        handler = self.handler
        if handler is None:
            raise AssertionError(f"No response configured for command: {command}")
        return handler(list(command))


class FakeProcess:
    """Stands in for a Popen process."""

    def __init__(self, stdout: str = "", stderr: str = "", returncode: int = 0) -> None:
        self.stderr = StringIO(stderr)
        self.stdout = StringIO(stdout)
        self.returncode = returncode

    def wait(self) -> int:
        return self.returncode


def complete(returncode: int = 0, stdout: str = "", stderr: str = "") -> CompletedProcess:
    """A completed ykman invocation."""
    return CompletedProcess([], returncode, stdout, stderr)


class FakeResult:
    """Stands in for the result of subprocess.run."""

    def __init__(self, returncode: int = 0, stdout: str = ""):
        self.returncode = returncode
        self.stdout = stdout


class FakeRun:
    """Stands in for subprocess.run: records every call and answers with configurable results."""

    def __init__(self):
        self.calls = []
        self.clipboard_content = ""
        self.returncode = 0
        self.stdout = ""

    def __call__(self, cmd, **kwargs):
        self.calls.append(cmd)
        if cmd[0] == "wl-paste":
            return FakeResult(0, stdout=self.clipboard_content)
        return FakeResult(self.returncode, stdout=self.stdout)
