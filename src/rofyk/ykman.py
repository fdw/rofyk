import sys
from subprocess import PIPE, Popen, run
from typing import Sequence

from .models.entry import Entry
from .notifier.notifier import Notifier


class Ykman:
    def __init__(self, notifier: Notifier) -> None:
        self.__notifier = notifier

    def list_entries(self, yubikeys: list[str] = []) -> list[Entry]:
        entries = []
        for serial in yubikeys or [""]:
            result = run(
                ["ykman", *(["--device", serial] if serial else []), "oath", "accounts", "list"],
                encoding="utf-8",
                capture_output=True,
            )

            if result.returncode != 0:
                if serial:
                    print(f"Could not list the accounts of Yubikey #{serial}. Is it connected?", file=sys.stderr)
                else:
                    print("Could not list the accounts from the Yubikey. Is it connected?", file=sys.stderr)
                print(result.stderr, file=sys.stderr, end="")
                exit(12)

            entries += self.__parse_accounts(result.stdout.strip("\n").split("\n"), serial)

        return entries

    def __parse_accounts(self, output: Sequence[str], serial: str) -> list[Entry]:
        entries = []
        for line in output:
            fields = line.split(":")
            entries.append(Entry(fields[0], fields[1] if len(fields) > 1 else "", serial))
        return entries

    def fetch_totp(self, entry: Entry) -> str:
        process = Popen(
            [
                "ykman",
                *(["--device", entry.serial] if entry.serial else []),
                "oath",
                "accounts",
                "code",
                "--single",
                f"{entry.name}:{entry.username}",
            ],
            stdout=PIPE,
            stderr=PIPE,
            encoding="utf-8",
        )
        assert process.stderr is not None
        assert process.stdout is not None

        first_line = process.stderr.readline()
        if "Touch your YubiKey" in first_line:
            self.__notifier.notify(f"Touch your YubiKey to get the TOTP for {entry.account_name}")
        stderr = first_line + process.stderr.read()

        totp = process.stdout.read()
        process.wait()

        if process.returncode != 0:
            print("Could not get a code from ykman. Did you touch your YubiKey in time?", file=sys.stderr)
            print(stderr, file=sys.stderr, end="")
            exit(13)

        return totp.strip("\n")
