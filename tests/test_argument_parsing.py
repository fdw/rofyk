import sys

import pytest

from rofyk.argument_parsing import parse_arguments
from rofyk.models.action import Action
from rofyk.models.keybinding import Keybinding


def parse(monkeypatch, *argv: str):
    monkeypatch.setattr("rofyk.argument_parsing.config_file_locations", [])
    monkeypatch.setattr(sys, "argv", ["rofyk", *argv])
    return parse_arguments()


def test_defaults(monkeypatch):
    args = parse(monkeypatch)

    assert args.action == Action.TYPE
    assert args.clear == 0
    assert args.use_cache is True
    assert args.key_delay == 0
    assert args.selector is None
    assert args.clipboarder is None
    assert args.typer is None
    assert args.use_notify_send is False


def test_clear_after(monkeypatch):
    args = parse(monkeypatch, "--clear-after", "42")

    assert args.clear == 42


def test_use_notify_send(monkeypatch):
    args = parse(monkeypatch, "--use-notify-send")

    assert args.use_notify_send is True


def test_clipboarder_accepts_wl_copy_legacy(monkeypatch):
    args = parse(monkeypatch, "--clipboarder", "wl-copy-legacy")

    assert args.clipboarder == "wl-copy-legacy"


def test_yubikey_defaults_to_no_filter(monkeypatch):
    args = parse(monkeypatch)

    assert args.yubikey == []


def test_yubikey_is_repeatable_and_keeps_serials_as_strings(monkeypatch):
    args = parse(monkeypatch, "--yubikey", "12345678", "--yubikey", "87654321")

    assert args.yubikey == ["12345678", "87654321"]


def test_keybindings_always_parse_to_real_actions(monkeypatch):
    args = parse(monkeypatch)

    assert len(args.parsed_keybindings) > 0
    for keybinding in args.parsed_keybindings:
        assert isinstance(keybinding, Keybinding)
        assert isinstance(keybinding.action, Action)


def test_help_describes_rofyk_not_bitwarden(monkeypatch, capsys):
    with pytest.raises(SystemExit) as excinfo:
        parse(monkeypatch, "--help")

    assert excinfo.value.code == 0
    output = capsys.readouterr().out
    assert "YubiKey" in output
    assert "Bitwarden" not in output
