from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="CourseModel",
            fields=[
                ("id", models.CharField(max_length=36, primary_key=True)),
                ("name", models.CharField(max_length=255)),
                ("description", models.TextField(blank=True, default="")),
                ("teacher_id", models.CharField(max_length=36, db_index=True)),
                ("is_active", models.BooleanField(default=True)),
            ],
            options={"db_table": "courses"},
        ),
        migrations.CreateModel(
            name="EnrollmentModel",
            fields=[
                ("id", models.BigAutoField(primary_key=True)),
                (
                    "course",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="enrollments",
                        to="courses.coursemodel",
                    ),
                ),
                ("student_id", models.CharField(max_length=36, db_index=True)),
            ],
            options={
                "db_table": "enrollments",
                "unique_together": {("course", "student_id")},
            },
        ),
    ]
