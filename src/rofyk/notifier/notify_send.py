import sys
from subprocess import run

from ..abstractionhelper import is_installed
from .notifier import Notifier


class NotifySendNotifier(Notifier):
    def notify(self, message: str) -> None:
        if not is_installed("notify-send"):
            print(
                "Could not send a notification because 'notify-send' is not installed. Please install libnotify.",
                file=sys.stderr,
            )
            return

        run(["notify-send", "-u", "normal", "rofyk", message])
