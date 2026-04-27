"""
Seed script — crea datos iniciales para la demo.
Ejecutar: python seed_data.py

Usuarios creados:
  admin@demo.com      / admin123      (ADMIN)
  teacher@demo.com    / teacher123    (TEACHER)
  teacher2@demo.com   / teacher123    (TEACHER)
  student1@demo.com   / student123   (STUDENT)
  student2@demo.com   / student123   (STUDENT)
"""
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from src.contexts.users.application.commands import RegisterUserCommand
from src.contexts.users.application.dtos import RegisterUserDTO
from src.contexts.courses.application.commands import (
    CreateCourseCommand, EnrollStudentCommand,
)
from src.contexts.courses.application.dtos import CreateCourseDTO, EnrollStudentDTO
from src.contexts.grades.application.commands import AssignGradeCommand
from src.contexts.grades.application.dtos import AssignGradeDTO
from src.contexts.users.infrastructure.repositories import DjangoUserRepository
from src.contexts.courses.infrastructure.repositories import DjangoCourseRepository
from src.contexts.grades.infrastructure.repositories import DjangoGradeRepository

urepo = DjangoUserRepository()
crepo = DjangoCourseRepository()
grepo = DjangoGradeRepository()

print("🌱 Seeding database...")

# ── 1. Users ────────────────────────────────────────────────────────────────
register = RegisterUserCommand(urepo)

users_data = [
    ("admin@demo.com",    "Admin Sistema",    "admin123",    "ADMIN"),
    ("teacher@demo.com",  "Prof. García",     "teacher123",  "TEACHER"),
    ("teacher2@demo.com", "Prof. Martínez",   "teacher123",  "TEACHER"),
    ("student1@demo.com", "Ana Torres",       "student123",  "STUDENT"),
    ("student2@demo.com", "Luis Paredes",     "student123",  "STUDENT"),
    ("student3@demo.com", "María Quispe",     "student123",  "STUDENT"),
]

created_users = {}
for email, name, pwd, role in users_data:
    try:
        u = register.execute(RegisterUserDTO(
            email=email, full_name=name, password=pwd, role_name=role
        ))
        created_users[email] = u.id
        print(f"  ✅ {role:<8} {email}")
    except Exception as e:
        # Already exists — fetch id
        existing = urepo.find_by_email(email)
        if existing:
            created_users[email] = existing.id
            print(f"  ⏭️  {role:<8} {email} (already exists)")
        else:
            print(f"  ❌ {email}: {e}")

# ── 2. Courses ───────────────────────────────────────────────────────────────
teacher1_id = created_users.get("teacher@demo.com")
teacher2_id = created_users.get("teacher2@demo.com")

courses_data = [
    ("Matemáticas I",   "Álgebra y cálculo básico",          teacher1_id),
    ("Historia",        "Historia del Perú y el mundo",       teacher1_id),
    ("Programación",    "Fundamentos de programación en Python", teacher2_id),
]

create_course = CreateCourseCommand(crepo, urepo)
created_courses = {}

for name, desc, tid in courses_data:
    try:
        c = create_course.execute(CreateCourseDTO(name=name, description=desc, teacher_id=tid))
        created_courses[name] = c.id
        print(f"  ✅ Course '{name}'")
    except Exception as e:
        existing = [c for c in crepo.find_all() if c.name == name]
        if existing:
            created_courses[name] = existing[0].id
            print(f"  ⏭️  Course '{name}' (already exists)")
        else:
            print(f"  ❌ Course '{name}': {e}")

# ── 3. Enroll students ───────────────────────────────────────────────────────
enroll = EnrollStudentCommand(crepo, urepo)

enrollments = [
    ("Matemáticas I",  "student1@demo.com"),
    ("Matemáticas I",  "student2@demo.com"),
    ("Historia",       "student1@demo.com"),
    ("Historia",       "student3@demo.com"),
    ("Programación",   "student2@demo.com"),
    ("Programación",   "student3@demo.com"),
]

for course_name, student_email in enrollments:
    cid = created_courses.get(course_name)
    sid = created_users.get(student_email)
    if not cid or not sid:
        continue
    try:
        enroll.execute(EnrollStudentDTO(course_id=cid, student_id=sid))
        print(f"  ✅ Enrolled {student_email} → {course_name}")
    except Exception as e:
        print(f"  ⏭️  {student_email} → {course_name} ({e})")

# ── 4. Assign some grades ────────────────────────────────────────────────────
assign = AssignGradeCommand(grepo, crepo, urepo)

grades_data = [
    ("Matemáticas I", "student1@demo.com", "teacher@demo.com",  17.5, "Excelente trabajo"),
    ("Matemáticas I", "student2@demo.com", "teacher@demo.com",  13.0, "Debe mejorar"),
    ("Historia",      "student1@demo.com", "teacher@demo.com",  15.0, "Buen análisis"),
    ("Historia",      "student3@demo.com", "teacher@demo.com",  18.0, "Sobresaliente"),
    ("Programación",  "student2@demo.com", "teacher2@demo.com", 16.5, "Buen código"),
    ("Programación",  "student3@demo.com", "teacher2@demo.com", 19.0, "Excelente"),
]

for course_name, student_email, teacher_email, value, comment in grades_data:
    cid = created_courses.get(course_name)
    sid = created_users.get(student_email)
    tid = created_users.get(teacher_email)
    if not cid or not sid or not tid:
        continue
    try:
        assign.execute(AssignGradeDTO(
            student_id=sid, course_id=cid, teacher_id=tid,
            value=value, comment=comment,
        ))
        print(f"  ✅ Grade {value} → {student_email} in {course_name}")
    except Exception as e:
        print(f"  ⏭️  Grade {student_email} in {course_name} ({e})")

print("\n✅ Seed complete!")
print("\nCredenciales para la demo:")
print("  Admin:    admin@demo.com    / admin123")
print("  Profesor: teacher@demo.com  / teacher123")
print("  Alumno:   student1@demo.com / student123")
