from rofyk.notifier.noop import NoopNotifier
from rofyk.notifier.notifier import Notifier
from rofyk.notifier.notify_send import NotifySendNotifier


def test_notifications_off_picks_noop():
    assert isinstance(Notifier.best_option(False), NoopNotifier)


def test_notifications_on_picks_notify_send():
    assert isinstance(Notifier.best_option(True), NotifySendNotifier)


def test_notify_send_is_called_with_rofyk_as_summary(monkeypatch, notify_send_run):
    monkeypatch.setattr("rofyk.notifier.notify_send.is_installed", lambda executable: True)

    message = "TOTP for Example:alice copied to clipboard"
    NotifySendNotifier().notify(message)

    assert notify_send_run.calls == [["notify-send", "-u", "normal", "rofyk", message]]


def test_missing_notify_send_prints_error_and_skips_notification(monkeypatch, notify_send_run, capsys):
    monkeypatch.setattr("rofyk.notifier.notify_send.is_installed", lambda executable: False)

    NotifySendNotifier().notify("TOTP for Example:alice copied to clipboard")

    assert notify_send_run.calls == []
    stderr = capsys.readouterr().err
    assert "notify-send" in stderr
    assert "libnotify" in stderr


def test_noop_sends_nothing():
    NoopNotifier().notify("message")
