"""Unit tests for AssignGradeCommand and UpdateGradeCommand."""
import pytest
from typing import Optional

from src.contexts.users.domain.entities import User
from src.contexts.users.domain.repositories import UserRepository
from src.contexts.courses.domain.entities import Course
from src.contexts.courses.domain.repositories import CourseRepository
from src.contexts.grades.domain.entities import Grade
from src.contexts.grades.domain.repositories import GradeRepository
from src.contexts.grades.application.commands import AssignGradeCommand, UpdateGradeCommand
from src.contexts.grades.application.dtos import AssignGradeDTO, UpdateGradeDTO
from src.shared.exceptions import EntityNotFound, UnauthorizedAction, InvalidValue
from src.shared.domain import DomainException


# ── In-memory fakes ─────────────────────────────────────────────────────────

class FakeUserRepo(UserRepository):
    def __init__(self, users): self._s = {u.id: u for u in users}
    def save(self, u): self._s[u.id] = u
    def find_by_id(self, uid): return self._s.get(uid)
    def find_by_email(self, e): return next((u for u in self._s.values() if str(u.email) == e), None)
    def find_all(self): return list(self._s.values())
    def find_by_role(self, r): return [u for u in self._s.values() if u.role.name == r]
    def delete(self, uid): self._s.pop(uid, None)


class FakeCourseRepo(CourseRepository):
    def __init__(self, courses): self._s = {c.id: c for c in courses}
    def save(self, c): self._s[c.id] = c
    def find_by_id(self, cid): return self._s.get(cid)
    def find_all(self): return list(self._s.values())
    def find_by_teacher(self, tid): return [c for c in self._s.values() if c.teacher_id == tid]
    def find_by_student(self, sid): return [c for c in self._s.values() if sid in c.student_ids]
    def delete(self, cid): self._s.pop(cid, None)


class FakeGradeRepo(GradeRepository):
    def __init__(self): self._s: dict[str, Grade] = {}
    def save(self, g): self._s[g.id] = g
    def find_by_id(self, gid): return self._s.get(gid)
    def find_by_student(self, sid): return [g for g in self._s.values() if g.student_id == sid]
    def find_by_course(self, cid): return [g for g in self._s.values() if g.course_id == cid]
    def find_by_teacher(self, tid): return [g for g in self._s.values() if g.teacher_id == tid]
    def find_by_student_and_course(self, sid, cid):
        return next((g for g in self._s.values() if g.student_id == sid and g.course_id == cid), None)


# ── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture
def teacher():
    return User.create("teacher@s.com", "Prof García", "pw", "TEACHER")

@pytest.fixture
def other_teacher():
    return User.create("other@s.com", "Prof Otro", "pw", "TEACHER")

@pytest.fixture
def student():
    return User.create("student@s.com", "Ana Torres", "pw", "STUDENT")

@pytest.fixture
def course(teacher, student):
    c = Course.create("Math", "desc", teacher.id)
    c.enroll_student(student.id)
    return c

@pytest.fixture
def repos(teacher, other_teacher, student, course):
    return (
        FakeGradeRepo(),
        FakeCourseRepo([course]),
        FakeUserRepo([teacher, other_teacher, student]),
    )

@pytest.fixture
def assign_cmd(repos):
    return AssignGradeCommand(*repos)


class TestAssignGradeCommand:

    def test_teacher_assigns_grade_to_enrolled_student(self, assign_cmd, teacher, student, course):
        dto = AssignGradeDTO(
            student_id=student.id, course_id=course.id,
            teacher_id=teacher.id, value=16.0, comment="Good"
        )
        result = assign_cmd.execute(dto)
        assert result.value == 16.0
        assert result.student_id == student.id

    def test_wrong_teacher_cannot_assign_grade(self, assign_cmd, other_teacher, student, course):
        dto = AssignGradeDTO(
            student_id=student.id, course_id=course.id,
            teacher_id=other_teacher.id, value=10.0
        )
        with pytest.raises(UnauthorizedAction):
            assign_cmd.execute(dto)

    def test_non_enrolled_student_raises(self, assign_cmd, teacher, course):
        dto = AssignGradeDTO(
            student_id="ghost-student", course_id=course.id,
            teacher_id=teacher.id, value=10.0
        )
        with pytest.raises(Exception):
            assign_cmd.execute(dto)

    def test_duplicate_grade_raises(self, assign_cmd, teacher, student, course):
        dto = AssignGradeDTO(
            student_id=student.id, course_id=course.id,
            teacher_id=teacher.id, value=15.0
        )
        assign_cmd.execute(dto)
        with pytest.raises(Exception):
            assign_cmd.execute(dto)

    def test_nonexistent_course_raises(self, assign_cmd, teacher, student):
        dto = AssignGradeDTO(
            student_id=student.id, course_id="ghost-course",
            teacher_id=teacher.id, value=10.0
        )
        with pytest.raises(EntityNotFound):
            assign_cmd.execute(dto)


class TestUpdateGradeCommand:

    def test_teacher_updates_own_grade(self, repos, teacher, student, course):
        grepo, crepo, urepo = repos
        # First assign
        g = Grade.create(student_id=student.id, course_id=course.id,
                         teacher_id=teacher.id, value=10.0)
        grepo.save(g)

        dto = UpdateGradeDTO(grade_id=g.id, teacher_id=teacher.id, value=18.0, comment="Improved")
        result = UpdateGradeCommand(grepo).execute(dto)
        assert result.value == 18.0
        assert result.comment == "Improved"

    def test_other_teacher_cannot_update_grade(self, repos, teacher, other_teacher, student, course):
        grepo, _, _ = repos
        g = Grade.create(student_id=student.id, course_id=course.id,
                         teacher_id=teacher.id, value=10.0)
        grepo.save(g)

        dto = UpdateGradeDTO(grade_id=g.id, teacher_id=other_teacher.id, value=5.0)
        with pytest.raises(UnauthorizedAction):
            UpdateGradeCommand(grepo).execute(dto)
