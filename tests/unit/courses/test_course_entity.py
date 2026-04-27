"""Unit tests for Course domain entity."""
import pytest
from src.contexts.courses.domain.entities import Course
from src.shared.exceptions import InvalidValue, DomainException


def make_course(**kwargs) -> Course:
    defaults = dict(
        name="Matemáticas I",
        description="Álgebra básica",
        teacher_id="teacher-uuid-1",
    )
    defaults.update(kwargs)
    return Course.create(**defaults)


class TestCourse:

    def test_create_course_with_valid_data(self):
        c = make_course()
        assert c.name == "Matemáticas I"
        assert c.teacher_id == "teacher-uuid-1"
        assert c.student_ids == []
        assert c.is_active is True

    def test_name_too_short_raises(self):
        with pytest.raises(InvalidValue):
            make_course(name="X")

    def test_enroll_student(self):
        c = make_course()
        c.enroll_student("student-1")
        assert "student-1" in c.student_ids

    def test_enroll_same_student_twice_raises(self):
        c = make_course()
        c.enroll_student("student-1")
        with pytest.raises(DomainException):
            c.enroll_student("student-1")

    def test_unenroll_student(self):
        c = make_course()
        c.enroll_student("student-1")
        c.unenroll_student("student-1")
        assert "student-1" not in c.student_ids

    def test_unenroll_non_enrolled_student_raises(self):
        c = make_course()
        with pytest.raises(DomainException):
            c.unenroll_student("ghost-student")

    def test_reassign_teacher(self):
        c = make_course()
        c.reassign_teacher("teacher-uuid-2")
        assert c.teacher_id == "teacher-uuid-2"

    def test_deactivate_course(self):
        c = make_course()
        c.deactivate()
        assert c.is_active is False

    def test_course_equality_by_id(self):
        c1 = make_course()
        c2 = Course(
            id=c1.id,
            name="Other Name",
            description="Other",
            teacher_id="other-teacher",
        )
        assert c1 == c2
