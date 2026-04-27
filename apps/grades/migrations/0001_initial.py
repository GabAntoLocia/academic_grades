from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="GradeModel",
            fields=[
                ("id", models.CharField(max_length=36, primary_key=True)),
                ("student_id", models.CharField(max_length=36, db_index=True)),
                ("course_id", models.CharField(max_length=36, db_index=True)),
                ("teacher_id", models.CharField(max_length=36, db_index=True)),
                ("value", models.FloatField()),
                ("comment", models.TextField(blank=True, default="")),
            ],
            options={
                "db_table": "grades",
                "unique_together": {("student_id", "course_id")},
            },
        ),
    ]
