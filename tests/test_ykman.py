from subprocess import CompletedProcess

import pytest

from rofyk.models.entry import Entry
from rofyk.ykman import Ykman


class YkmanScript:
    def __init__(self, handler):
        self.handler = handler
        self.commands = []

    def __call__(self, command, **kwargs):
        self.commands.append(list(command))
        return self.handler(list(command))


def complete(returncode: int = 0, stdout: str = "", stderr: str = "") -> CompletedProcess:
    return CompletedProcess([], returncode, stdout, stderr)


def install(monkeypatch, handler) -> YkmanScript:
    script = YkmanScript(handler)
    monkeypatch.setattr("rofyk.ykman.run", script)
    return script


def test_connected_yubikey_needs_only_one_call(monkeypatch):
    def handler(command):
        if command == ["ykman", "oath", "accounts", "list"]:
            return complete(stdout="GitHub:alice\nExample:bob\n")
        raise AssertionError(command)

    script = install(monkeypatch, handler)

    entries = Ykman().list_entries()

    assert entries == [Entry("GitHub", "alice"), Entry("Example", "bob")]
    assert script.commands == [["ykman", "oath", "accounts", "list"]]


def test_failing_ykman_aborts_with_its_own_error(monkeypatch, capsys):
    install(monkeypatch, lambda command: complete(returncode=1, stderr="OATH app is locked"))

    with pytest.raises(SystemExit) as excinfo:
        Ykman().list_entries()

    assert excinfo.value.code == 12
    err = capsys.readouterr().err
    assert "Could not list the accounts" in err
    assert "Is it connected?" in err
    assert "OATH app is locked" in err


def test_yubikey_filter_calls_ykman_per_device(monkeypatch):
    def handler(command):
        if command == ["ykman", "--device", "12345678", "oath", "accounts", "list"]:
            return complete(stdout="GitHub:alice\n")
        if command == ["ykman", "--device", "87654321", "oath", "accounts", "list"]:
            return complete(stdout="Example:bob\n")
        raise AssertionError(command)

    script = install(monkeypatch, handler)

    entries = Ykman().list_entries(["87654321", "12345678"])

    assert entries == [Entry("Example", "bob", "87654321"), Entry("GitHub", "alice", "12345678")]
    assert script.commands == [
        ["ykman", "--device", "87654321", "oath", "accounts", "list"],
        ["ykman", "--device", "12345678", "oath", "accounts", "list"],
    ]


def test_fetch_totp_selects_the_entries_device(monkeypatch):
    script = install(monkeypatch, lambda command: complete(stdout="123456\n"))

    assert Ykman().fetch_totp(Entry("GitHub", "alice", "12345678")) == "123456"
    assert script.commands == [
        ["ykman", "--device", "12345678", "oath", "accounts", "code", "--single", "GitHub:alice"]
    ]


def test_fetch_totp_without_serial_calls_ykman_plainly(monkeypatch):
    script = install(monkeypatch, lambda command: complete(stdout="654321\n"))

    Ykman().fetch_totp(Entry("GitHub", "alice"))

    assert script.commands == [["ykman", "oath", "accounts", "code", "--single", "GitHub:alice"]]
