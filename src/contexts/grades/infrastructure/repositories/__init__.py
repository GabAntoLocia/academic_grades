"""Grades context — Django ORM repository (adapter)."""
from typing import Optional
from src.contexts.grades.domain.entities import Grade
from src.contexts.grades.domain.repositories import GradeRepository


class DjangoGradeRepository(GradeRepository):

    def save(self, grade: Grade) -> None:
        from apps.grades.models import GradeModel
        GradeModel.objects.update_or_create(
            id=grade.id,
            defaults={
                "student_id": grade.student_id,
                "course_id": grade.course_id,
                "teacher_id": grade.teacher_id,
                "value": grade.value,
                "comment": grade.comment,
            },
        )

    def find_by_id(self, grade_id: str) -> Optional[Grade]:
        from apps.grades.models import GradeModel
        try:
            return self._to_domain(GradeModel.objects.get(id=grade_id))
        except GradeModel.DoesNotExist:
            return None

    def find_by_student(self, student_id: str) -> list[Grade]:
        from apps.grades.models import GradeModel
        return [self._to_domain(g) for g in GradeModel.objects.filter(student_id=student_id)]

    def find_by_course(self, course_id: str) -> list[Grade]:
        from apps.grades.models import GradeModel
        return [self._to_domain(g) for g in GradeModel.objects.filter(course_id=course_id)]

    def find_by_student_and_course(self, student_id: str, course_id: str) -> Optional[Grade]:
        from apps.grades.models import GradeModel
        try:
            return self._to_domain(
                GradeModel.objects.get(student_id=student_id, course_id=course_id)
            )
        except GradeModel.DoesNotExist:
            return None

    def find_by_teacher(self, teacher_id: str) -> list[Grade]:
        from apps.grades.models import GradeModel
        return [self._to_domain(g) for g in GradeModel.objects.filter(teacher_id=teacher_id)]

    @staticmethod
    def _to_domain(model) -> Grade:
        return Grade(
            id=model.id,
            student_id=model.student_id,
            course_id=model.course_id,
            teacher_id=model.teacher_id,
            value=model.value,
            comment=model.comment,
        )
