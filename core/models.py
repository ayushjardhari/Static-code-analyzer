from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Severity(Enum):
    ERROR = "ERROR"
    WARNING = "WARNING"
    INFO = "INFO"


@dataclass
class Violation:
    rule: str
    message: str
    line: int
    severity: Severity = Severity.WARNING
    col: Optional[int] = None
    language: str = "unknown"

    def __str__(self) -> str:

        location = f"Line {self.line}"

        if self.col is not None:
            location += f":{self.col}"

        return (
            f"[{self.severity.value}] "
            f"{location} | "
            f"{self.rule}: {self.message}"
        )

    def to_dict(self):

        return {
            "rule": self.rule,
            "message": self.message,
            "line": self.line,
            "col": self.col,
            "severity": self.severity.value,
            "language": self.language,
        }