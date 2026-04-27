"""Django ORM models — Grades context."""
from django.db import models


class GradeModel(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    student_id = models.CharField(max_length=36, db_index=True)
    course_id = models.CharField(max_length=36, db_index=True)
    teacher_id = models.CharField(max_length=36, db_index=True)
    value = models.FloatField()
    comment = models.TextField(blank=True, default="")

    class Meta:
        db_table = "grades"
        unique_together = ("student_id", "course_id")

    def __str__(self):
        return f"Grade({self.value}) student={self.student_id} course={self.course_id}"
