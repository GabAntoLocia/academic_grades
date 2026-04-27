"""Users context — value objects."""
from __future__ import annotations
import re
from dataclasses import dataclass
from src.shared.domain import ValueObject
from src.shared.exceptions import InvalidValue


@dataclass(frozen=True)
class Email(ValueObject):
    value: str

    def __post_init__(self):
        if not re.match(r"^[\w.\-+]+@[\w\-]+\.\w{2,}$", self.value):
            raise InvalidValue(f"'{self.value}' is not a valid email.")

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class FullName(ValueObject):
    value: str

    def __post_init__(self):
        if not self.value or len(self.value.strip()) < 2:
            raise InvalidValue("Full name must be at least 2 characters.")

    def __str__(self) -> str:
        return self.value.strip()


@dataclass(frozen=True)
class HashedPassword(ValueObject):
    value: str

    def __str__(self) -> str:
        return self.value
