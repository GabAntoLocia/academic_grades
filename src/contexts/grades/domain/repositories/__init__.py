"""Grades context — repository port."""
from abc import ABC, abstractmethod
from typing import Optional
from src.contexts.grades.domain.entities import Grade


class GradeRepository(ABC):

    @abstractmethod
    def save(self, grade: Grade) -> None: ...

    @abstractmethod
    def find_by_id(self, grade_id: str) -> Optional[Grade]: ...

    @abstractmethod
    def find_by_student(self, student_id: str) -> list[Grade]: ...

    @abstractmethod
    def find_by_course(self, course_id: str) -> list[Grade]: ...

    @abstractmethod
    def find_by_student_and_course(self, student_id: str, course_id: str) -> Optional[Grade]: ...

    @abstractmethod
    def find_by_teacher(self, teacher_id: str) -> list[Grade]: ...
