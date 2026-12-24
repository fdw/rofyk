from dataclasses import dataclass
from enum import Enum


class Action(Enum):
    TYPE = "type"
    COPY = "copy"
    PRINT = "print"


@dataclass(frozen=True)
class CANCEL:
    pass


@dataclass(frozen=True)
class DEFAULT:
    pass
