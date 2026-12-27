import sys
from subprocess import run
from typing import Sequence

from .models.entry import Entry


class Ykman:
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
        return run(
            [
                "ykman",
                *(["--device", entry.serial] if entry.serial else []),
                "oath",
                "accounts",
                "code",
                "--single",
                f"{entry.name}:{entry.username}",
            ],
            capture_output=True,
            encoding="utf-8",
        ).stdout.strip("\n")
