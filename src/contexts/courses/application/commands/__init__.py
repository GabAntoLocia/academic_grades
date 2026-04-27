"""Courses context — application commands."""
from src.contexts.courses.domain.entities import Course
from src.contexts.courses.domain.repositories import CourseRepository
from src.contexts.users.domain.repositories import UserRepository
from src.contexts.courses.application.dtos import (
    CreateCourseDTO, UpdateCourseDTO, EnrollStudentDTO, CourseResponseDTO
)
from src.contexts.users.domain.entities import Permission
from src.shared.exceptions import EntityNotFound, InvalidValue, UnauthorizedAction


class CreateCourseCommand:
    def __init__(self, course_repo: CourseRepository, user_repo: UserRepository):
        self._courses = course_repo
        self._users = user_repo

    def execute(self, dto: CreateCourseDTO) -> CourseResponseDTO:
        teacher = self._users.find_by_id(dto.teacher_id)
        if not teacher:
            raise EntityNotFound("User (teacher)", dto.teacher_id)
        if teacher.role.name != "TEACHER":
            raise InvalidValue(f"User '{dto.teacher_id}' does not have TEACHER role.")

        course = Course.create(
            name=dto.name,
            description=dto.description,
            teacher_id=dto.teacher_id,
        )
        self._courses.save(course)
        return CourseResponseDTO.from_domain(course)


class UpdateCourseCommand:
    def __init__(self, course_repo: CourseRepository, user_repo: UserRepository):
        self._courses = course_repo
        self._users = user_repo

    def execute(self, dto: UpdateCourseDTO) -> CourseResponseDTO:
        course = self._courses.find_by_id(dto.course_id)
        if not course:
            raise EntityNotFound("Course", dto.course_id)

        if dto.name:
            course.name = dto.name.strip()
        if dto.description is not None:
            course.description = dto.description
        if dto.teacher_id:
            teacher = self._users.find_by_id(dto.teacher_id)
            if not teacher or teacher.role.name != "TEACHER":
                raise InvalidValue(f"User '{dto.teacher_id}' is not a TEACHER.")
            course.reassign_teacher(dto.teacher_id)

        self._courses.save(course)
        return CourseResponseDTO.from_domain(course)


class EnrollStudentCommand:
    def __init__(self, course_repo: CourseRepository, user_repo: UserRepository):
        self._courses = course_repo
        self._users = user_repo

    def execute(self, dto: EnrollStudentDTO) -> CourseResponseDTO:
        course = self._courses.find_by_id(dto.course_id)
        if not course:
            raise EntityNotFound("Course", dto.course_id)

        student = self._users.find_by_id(dto.student_id)
        if not student:
            raise EntityNotFound("User (student)", dto.student_id)
        if student.role.name != "STUDENT":
            raise InvalidValue(f"User '{dto.student_id}' does not have STUDENT role.")

        course.enroll_student(dto.student_id)
        self._courses.save(course)
        return CourseResponseDTO.from_domain(course)


class UnenrollStudentCommand:
    def __init__(self, course_repo: CourseRepository, user_repo: UserRepository):
        self._courses = course_repo
        self._users = user_repo

    def execute(self, dto: EnrollStudentDTO) -> CourseResponseDTO:
        course = self._courses.find_by_id(dto.course_id)
        if not course:
            raise EntityNotFound("Course", dto.course_id)
        course.unenroll_student(dto.student_id)
        self._courses.save(course)
        return CourseResponseDTO.from_domain(course)


class DeleteCourseCommand:
    def __init__(self, course_repo: CourseRepository):
        self._courses = course_repo

    def execute(self, course_id: str) -> None:
        if not self._courses.find_by_id(course_id):
            raise EntityNotFound("Course", course_id)
        self._courses.delete(course_id)
