"""Courses context — DTOs."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class CreateCourseDTO:
    name: str
    description: str
    teacher_id: str


@dataclass
class UpdateCourseDTO:
    course_id: str
    name: Optional[str] = None
    description: Optional[str] = None
    teacher_id: Optional[str] = None


@dataclass
class EnrollStudentDTO:
    course_id: str
    student_id: str


@dataclass
class CourseResponseDTO:
    id: str
    name: str
    description: str
    teacher_id: str
    student_ids: list[str]
    is_active: bool

    @classmethod
    def from_domain(cls, course) -> "CourseResponseDTO":
        return cls(
            id=course.id,
            name=course.name,
            description=course.description,
            teacher_id=course.teacher_id,
            student_ids=course.student_ids,
            is_active=course.is_active,
        )
