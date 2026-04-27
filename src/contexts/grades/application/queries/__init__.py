"""Grades context — application queries."""
from src.contexts.grades.domain.repositories import GradeRepository
from src.contexts.grades.application.dtos import GradeResponseDTO
from src.shared.exceptions import EntityNotFound


class GetGradeByIdQuery:
    def __init__(self, repo: GradeRepository):
        self._repo = repo

    def execute(self, grade_id: str) -> GradeResponseDTO:
        grade = self._repo.find_by_id(grade_id)
        if not grade:
            raise EntityNotFound("Grade", grade_id)
        return GradeResponseDTO.from_domain(grade)


class GetGradesByStudentQuery:
    """Used by STUDENT (own grades) and TEACHER / ADMIN."""
    def __init__(self, repo: GradeRepository):
        self._repo = repo

    def execute(self, student_id: str) -> list[GradeResponseDTO]:
        return [GradeResponseDTO.from_domain(g) for g in self._repo.find_by_student(student_id)]


class GetGradesByCourseQuery:
    def __init__(self, repo: GradeRepository):
        self._repo = repo

    def execute(self, course_id: str) -> list[GradeResponseDTO]:
        return [GradeResponseDTO.from_domain(g) for g in self._repo.find_by_course(course_id)]


class GetGradesByTeacherQuery:
    def __init__(self, repo: GradeRepository):
        self._repo = repo

    def execute(self, teacher_id: str) -> list[GradeResponseDTO]:
        return [GradeResponseDTO.from_domain(g) for g in self._repo.find_by_teacher(teacher_id)]
