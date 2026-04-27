"""Django ORM models — Courses context."""
from django.db import models


class CourseModel(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    teacher_id = models.CharField(max_length=36, db_index=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "courses"

    def __str__(self):
        return self.name


class EnrollmentModel(models.Model):
    """Junction table: course ↔ student (many-to-many via explicit model)."""
    course = models.ForeignKey(CourseModel, on_delete=models.CASCADE, related_name="enrollments")
    student_id = models.CharField(max_length=36, db_index=True)

    class Meta:
        db_table = "enrollments"
        unique_together = ("course", "student_id")

    def __str__(self):
        return f"{self.student_id} enrolled in {self.course_id}"
