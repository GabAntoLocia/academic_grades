"""Courses context — repository port."""
from abc import ABC, abstractmethod
from typing import Optional
from src.contexts.courses.domain.entities import Course


class CourseRepository(ABC):

    @abstractmethod
    def save(self, course: Course) -> None: ...

    @abstractmethod
    def find_by_id(self, course_id: str) -> Optional[Course]: ...

    @abstractmethod
    def find_all(self) -> list[Course]: ...

    @abstractmethod
    def find_by_teacher(self, teacher_id: str) -> list[Course]: ...

    @abstractmethod
    def find_by_student(self, student_id: str) -> list[Course]: ...

    @abstractmethod
    def delete(self, course_id: str) -> None: ...
