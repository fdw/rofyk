from dataclasses import dataclass
from functools import cached_property
from hashlib import sha1

SEPARATOR = "\N{KEY}"


@dataclass(frozen=True)
class Entry:
    name: str
    username: str = ""
    serial: str = ""

    @property
    def account_name(self) -> str:
        return self.name if not self.username else f"{self.name}:{self.username}"

    @cached_property
    def hashed(self) -> str:
        m = sha1()
        m.update(SEPARATOR.join((self.name, self.username, self.serial)).encode())
        return m.hexdigest()
