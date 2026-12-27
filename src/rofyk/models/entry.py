from dataclasses import dataclass
from functools import cached_property
from hashlib import sha1

SEPARATOR = "\N{KEY}"


@dataclass(frozen=True)
class Entry:
    name: str
    username: str = ""
    serial: str = ""

    @cached_property
    def hashed(self) -> str:
        m = sha1()
        m.update(SEPARATOR.join((self.name, self.username, self.serial)).encode())
        return m.hexdigest()
