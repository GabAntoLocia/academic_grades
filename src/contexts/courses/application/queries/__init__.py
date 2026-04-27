"""Courses context — application queries."""
from src.contexts.courses.domain.repositories import CourseRepository
from src.contexts.courses.application.dtos import CourseResponseDTO
from src.shared.exceptions import EntityNotFound


class GetCourseByIdQuery:
    def __init__(self, repo: CourseRepository):
        self._repo = repo

    def execute(self, course_id: str) -> CourseResponseDTO:
        course = self._repo.find_by_id(course_id)
        if not course:
            raise EntityNotFound("Course", course_id)
        return CourseResponseDTO.from_domain(course)


class GetAllCoursesQuery:
    def __init__(self, repo: CourseRepository):
        self._repo = repo

    def execute(self) -> list[CourseResponseDTO]:
        return [CourseResponseDTO.from_domain(c) for c in self._repo.find_all()]


class GetCoursesByTeacherQuery:
    def __init__(self, repo: CourseRepository):
        self._repo = repo

    def execute(self, teacher_id: str) -> list[CourseResponseDTO]:
        return [CourseResponseDTO.from_domain(c) for c in self._repo.find_by_teacher(teacher_id)]


class GetCoursesByStudentQuery:
    def __init__(self, repo: CourseRepository):
        self._repo = repo

    def execute(self, student_id: str) -> list[CourseResponseDTO]:
        return [CourseResponseDTO.from_domain(c) for c in self._repo.find_by_student(student_id)]
