"""Grades context — application commands."""
from src.contexts.grades.domain.entities import Grade
from src.contexts.grades.domain.repositories import GradeRepository
from src.contexts.courses.domain.repositories import CourseRepository
from src.contexts.users.domain.repositories import UserRepository
from src.contexts.grades.application.dtos import AssignGradeDTO, UpdateGradeDTO, GradeResponseDTO
from src.shared.exceptions import EntityNotFound, UnauthorizedAction, DomainException


class AssignGradeCommand:
    """Teacher assigns a grade to a student in a course."""

    def __init__(
        self,
        grade_repo: GradeRepository,
        course_repo: CourseRepository,
        user_repo: UserRepository,
    ):
        self._grades = grade_repo
        self._courses = course_repo
        self._users = user_repo

    def execute(self, dto: AssignGradeDTO) -> GradeResponseDTO:
        # 1. Validate course exists
        course = self._courses.find_by_id(dto.course_id)
        if not course:
            raise EntityNotFound("Course", dto.course_id)

        # 2. Validate teacher owns the course
        if course.teacher_id != dto.teacher_id:
            raise UnauthorizedAction("assign grade to a course you do not teach")

        # 3. Validate student is enrolled
        if dto.student_id not in course.student_ids:
            raise DomainException(
                f"Student '{dto.student_id}' is not enrolled in course '{dto.course_id}'."
            )

        # 4. Prevent duplicate grade for same student+course
        existing = self._grades.find_by_student_and_course(dto.student_id, dto.course_id)
        if existing:
            raise DomainException(
                f"Grade already exists for student '{dto.student_id}' "
                f"in course '{dto.course_id}'. Use update instead."
            )

        grade = Grade.create(
            student_id=dto.student_id,
            course_id=dto.course_id,
            teacher_id=dto.teacher_id,
            value=dto.value,
            comment=dto.comment,
        )
        self._grades.save(grade)
        return GradeResponseDTO.from_domain(grade)


class UpdateGradeCommand:
    """Teacher updates an existing grade (only the same teacher who assigned it)."""

    def __init__(self, grade_repo: GradeRepository):
        self._grades = grade_repo

    def execute(self, dto: UpdateGradeDTO) -> GradeResponseDTO:
        grade = self._grades.find_by_id(dto.grade_id)
        if not grade:
            raise EntityNotFound("Grade", dto.grade_id)

        if grade.teacher_id != dto.teacher_id:
            raise UnauthorizedAction("update a grade you did not assign")

        grade.update(dto.value, dto.comment)
        self._grades.save(grade)
        return GradeResponseDTO.from_domain(grade)
