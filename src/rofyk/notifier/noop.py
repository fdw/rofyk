from .notifier import Notifier


class NoopNotifier(Notifier):
    def notify(self, message: str) -> None:
        pass
