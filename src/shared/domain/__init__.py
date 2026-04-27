"""
Shared Kernel — Domain base classes.
Every domain entity and value object in any bounded context inherits from here.
"""
from __future__ import annotations
from abc import ABC
from dataclasses import dataclass
from typing import Any
import uuid


class Entity(ABC):
    """
    Base for domain entities.
    Identity is determined solely by `id`, not by attribute values.
    """
    def __eq__(self, other: Any) -> bool:
        if not isinstance(other, self.__class__):
            return False
        return self.id == other.id  # type: ignore[attr-defined]

    def __hash__(self) -> int:
        return hash(self.id)  # type: ignore[attr-defined]


@dataclass(frozen=True)
class ValueObject(ABC):
    """
    Base for value objects.
    Identity is determined by all attribute values (immutable).
    """
    pass


def generate_id() -> str:
    """Produce a new UUID4 string as domain entity identifier."""
    return str(uuid.uuid4())
