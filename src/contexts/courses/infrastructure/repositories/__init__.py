"""Courses context — Django ORM repository (adapter)."""
from typing import Optional
from src.contexts.courses.domain.entities import Course
from src.contexts.courses.domain.repositories import CourseRepository


class DjangoCourseRepository(CourseRepository):

    def save(self, course: Course) -> None:
        from apps.courses.models import CourseModel, EnrollmentModel

        obj, _ = CourseModel.objects.update_or_create(
            id=course.id,
            defaults={
                "name": course.name,
                "description": course.description,
                "teacher_id": course.teacher_id,
                "is_active": course.is_active,
            },
        )
        # Sync enrollments: replace with current student_ids
        existing = set(EnrollmentModel.objects.filter(course=obj).values_list("student_id", flat=True))
        desired = set(course.student_ids)

        to_add = desired - existing
        to_remove = existing - desired

        for sid in to_add:
            EnrollmentModel.objects.create(course=obj, student_id=sid)
        EnrollmentModel.objects.filter(course=obj, student_id__in=to_remove).delete()

    def find_by_id(self, course_id: str) -> Optional[Course]:
        from apps.courses.models import CourseModel
        try:
            return self._to_domain(CourseModel.objects.prefetch_related("enrollments").get(id=course_id))
        except CourseModel.DoesNotExist:
            return None

    def find_all(self) -> list[Course]:
        from apps.courses.models import CourseModel
        return [self._to_domain(c) for c in CourseModel.objects.prefetch_related("enrollments").all()]

    def find_by_teacher(self, teacher_id: str) -> list[Course]:
        from apps.courses.models import CourseModel
        return [
            self._to_domain(c)
            for c in CourseModel.objects.prefetch_related("enrollments").filter(teacher_id=teacher_id)
        ]

    def find_by_student(self, student_id: str) -> list[Course]:
        from apps.courses.models import CourseModel
        return [
            self._to_domain(c)
            for c in CourseModel.objects.prefetch_related("enrollments").filter(
                enrollments__student_id=student_id
            )
        ]

    def delete(self, course_id: str) -> None:
        from apps.courses.models import CourseModel
        CourseModel.objects.filter(id=course_id).delete()

    @staticmethod
    def _to_domain(model) -> Course:
        student_ids = list(model.enrollments.values_list("student_id", flat=True))
        return Course(
            id=model.id,
            name=model.name,
            description=model.description,
            teacher_id=model.teacher_id,
            student_ids=student_ids,
            is_active=model.is_active,
        )
