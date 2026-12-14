# Model dataclassess & Enum values for use in other files

from dataclasses import dataclass
from enum import Enum


class LogLevel(Enum):
    ERROR = "ERROR"
    FATAL = "FATAL"
    INFO = "INFO"
    NONE = "NONE"
    WARNING = "WARNING"


@dataclass
class ErrorLine:
    container: str
    line: str


@dataclass
class Fingerprint:
    container: str
    pattern: str
    example: str
    count: int
