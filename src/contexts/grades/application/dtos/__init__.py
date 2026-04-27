"""Grades context — DTOs."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class AssignGradeDTO:
    student_id: str
    course_id: str
    teacher_id: str
    value: float
    comment: str = ""


@dataclass
class UpdateGradeDTO:
    grade_id: str
    teacher_id: str   # validated: only the same teacher can update
    value: float
    comment: str = ""


@dataclass
class GradeResponseDTO:
    id: str
    student_id: str
    course_id: str
    teacher_id: str
    value: float
    comment: str

    @classmethod
    def from_domain(cls, grade) -> "GradeResponseDTO":
        return cls(
            id=grade.id,
            student_id=grade.student_id,
            course_id=grade.course_id,
            teacher_id=grade.teacher_id,
            value=grade.value,
            comment=grade.comment,
        )
