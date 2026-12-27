import pytest

from rofyk.models.entry import Entry
from rofyk.ykman import Ykman
from tests.fakes import FakeNotifier, FakeProcess, complete


def test_connected_yubikey_needs_only_one_call(ykman_run):
    def handler(command):
        if command == ["ykman", "oath", "accounts", "list"]:
            return complete(stdout="GitHub:alice\nExample:bob\n")
        raise AssertionError(command)

    ykman_run.handler = handler

    entries = Ykman(FakeNotifier()).list_entries()

    assert entries == [Entry("GitHub", "alice"), Entry("Example", "bob")]
    assert ykman_run.commands == [["ykman", "oath", "accounts", "list"]]


def test_failing_ykman_aborts_with_its_own_error(ykman_run, capsys):
    ykman_run.handler = lambda command: complete(returncode=1, stderr="OATH app is locked")

    with pytest.raises(SystemExit) as excinfo:
        Ykman(FakeNotifier()).list_entries()

    assert excinfo.value.code == 12
    err = capsys.readouterr().err
    assert "Could not list the accounts" in err
    assert "Is it connected?" in err
    assert "OATH app is locked" in err


def test_yubikey_filter_calls_ykman_per_device(ykman_run):
    def handler(command):
        if command == ["ykman", "--device", "12345678", "oath", "accounts", "list"]:
            return complete(stdout="GitHub:alice\n")
        if command == ["ykman", "--device", "87654321", "oath", "accounts", "list"]:
            return complete(stdout="Example:bob\n")
        raise AssertionError(command)

    ykman_run.handler = handler

    entries = Ykman(FakeNotifier()).list_entries(["87654321", "12345678"])

    assert entries == [Entry("Example", "bob", "87654321"), Entry("GitHub", "alice", "12345678")]
    assert ykman_run.commands == [
        ["ykman", "--device", "87654321", "oath", "accounts", "list"],
        ["ykman", "--device", "12345678", "oath", "accounts", "list"],
    ]


def test_fetch_totp_selects_the_entries_device(ykman_popen):
    ykman_popen.handler = lambda command: FakeProcess(stdout="123456\n")

    assert Ykman(FakeNotifier()).fetch_totp(Entry("GitHub", "alice", "12345678")) == "123456"
    assert ykman_popen.commands == [
        ["ykman", "--device", "12345678", "oath", "accounts", "code", "--single", "GitHub:alice"]
    ]


def test_fetch_totp_without_serial_calls_ykman_plainly(ykman_popen):
    ykman_popen.handler = lambda command: FakeProcess(stdout="654321\n")

    Ykman(FakeNotifier()).fetch_totp(Entry("GitHub", "alice"))

    assert ykman_popen.commands == [["ykman", "oath", "accounts", "code", "--single", "GitHub:alice"]]


def test_fetch_totp_notifies_when_yubikey_needs_touch(ykman_popen):
    notifier = FakeNotifier()
    ykman_popen.handler = lambda command: FakeProcess(stdout="123456\n", stderr="Touch your YubiKey...\n")

    totp = Ykman(notifier).fetch_totp(Entry("GitHub", "alice", "12345678"))

    assert totp == "123456"
    assert notifier.notified == ["Touch your YubiKey to get the TOTP for GitHub:alice"]


def test_fetch_totp_does_not_notify_without_touch_prompt(ykman_popen):
    notifier = FakeNotifier()
    ykman_popen.handler = lambda command: FakeProcess(stdout="654321\n")

    totp = Ykman(notifier).fetch_totp(Entry("GitHub", "alice"))

    assert totp == "654321"
    assert notifier.notified == []


def test_touch_timeout_notifies_and_reports_the_failure(ykman_popen, capsys):
    notifier = FakeNotifier()
    ykman_popen.handler = lambda command: FakeProcess(
        returncode=1, stderr="Touch your YubiKey...\nTouch account timed out!\n"
    )

    with pytest.raises(SystemExit) as excinfo:
        Ykman(notifier).fetch_totp(Entry("GitHub", "alice"))

    assert excinfo.value.code == 13
    assert notifier.notified == ["Touch your YubiKey to get the TOTP for GitHub:alice"]
    err = capsys.readouterr().err
    assert "Could not get a code from ykman" in err
    assert "Touch account timed out!" in err


def test_fetch_totp_failure_prints_ykman_error_and_exits(ykman_popen, capsys):
    ykman_popen.handler = lambda command: FakeProcess(returncode=1, stderr="Touch account timed out!\n")

    with pytest.raises(SystemExit) as excinfo:
        Ykman(FakeNotifier()).fetch_totp(Entry("GitHub", "alice"))

    assert excinfo.value.code == 13
    err = capsys.readouterr().err
    assert "Could not get a code from ykman" in err
    assert "Did you touch your YubiKey in time?" in err
    assert "Touch account timed out!" in err
