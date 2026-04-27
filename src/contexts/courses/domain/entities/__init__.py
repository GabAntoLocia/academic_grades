"""Courses context — domain entities."""
from __future__ import annotations
from dataclasses import dataclass, field
from src.shared.domain import Entity, generate_id
from src.shared.exceptions import InvalidValue, DomainException


@dataclass(eq=False)
class Course(Entity):
    id: str
    name: str
    description: str
    teacher_id: str       # FK to User (role=TEACHER)
    student_ids: list[str] = field(default_factory=list)
    is_active: bool = True

    def __post_init__(self):
        if not self.name or len(self.name.strip()) < 2:
            raise InvalidValue("Course name must be at least 2 characters.")

    def enroll_student(self, student_id: str) -> None:
        if student_id in self.student_ids:
            raise DomainException(f"Student '{student_id}' is already enrolled.")
        self.student_ids.append(student_id)

    def unenroll_student(self, student_id: str) -> None:
        if student_id not in self.student_ids:
            raise DomainException(f"Student '{student_id}' is not enrolled.")
        self.student_ids.remove(student_id)

    def reassign_teacher(self, new_teacher_id: str) -> None:
        self.teacher_id = new_teacher_id

    def deactivate(self) -> None:
        self.is_active = False

    @classmethod
    def create(cls, name: str, description: str, teacher_id: str) -> "Course":
        return cls(
            id=generate_id(),
            name=name.strip(),
            description=description,
            teacher_id=teacher_id,
        )
