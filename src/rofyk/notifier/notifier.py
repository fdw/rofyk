from abc import ABC, abstractmethod


class Notifier(ABC):
    @staticmethod
    def best_option(use_notifications: bool) -> "Notifier":
        from .noop import NoopNotifier
        from .notify_send import NotifySendNotifier

        if use_notifications:
            return NotifySendNotifier()
        return NoopNotifier()

    @abstractmethod
    def notify(self, message: str) -> None:
        pass
