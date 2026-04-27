"""Grades context — domain entities."""
from __future__ import annotations
from dataclasses import dataclass
from src.shared.domain import Entity, generate_id
from src.shared.exceptions import InvalidValue


@dataclass(eq=False)
class Grade(Entity):
    id: str
    student_id: str
    course_id: str
    teacher_id: str
    value: float        # 0.0 – 20.0 (Peruvian scale, adaptable)
    comment: str = ""

    def __post_init__(self):
        self._validate_value(self.value)

    @staticmethod
    def _validate_value(value: float) -> None:
        if not (0.0 <= value <= 20.0):
            raise InvalidValue(f"Grade value must be between 0 and 20, got {value}.")

    def update(self, new_value: float, comment: str = "") -> None:
        self._validate_value(new_value)
        self.value = new_value
        self.comment = comment

    @classmethod
    def create(
        cls,
        student_id: str,
        course_id: str,
        teacher_id: str,
        value: float,
        comment: str = "",
    ) -> "Grade":
        return cls(
            id=generate_id(),
            student_id=student_id,
            course_id=course_id,
            teacher_id=teacher_id,
            value=value,
            comment=comment,
        )
