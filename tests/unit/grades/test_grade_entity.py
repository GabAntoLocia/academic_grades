"""Unit tests for Grade domain entity."""
import pytest
from src.contexts.grades.domain.entities import Grade
from src.shared.exceptions import InvalidValue


def make_grade(**kwargs) -> Grade:
    defaults = dict(
        student_id="student-1",
        course_id="course-1",
        teacher_id="teacher-1",
        value=15.0,
        comment="Bien",
    )
    defaults.update(kwargs)
    return Grade.create(**defaults)


class TestGrade:

    def test_create_grade_with_valid_value(self):
        g = make_grade(value=15.0)
        assert g.value == 15.0

    def test_create_grade_at_boundaries(self):
        assert make_grade(value=0.0).value == 0.0
        assert make_grade(value=20.0).value == 20.0

    def test_value_above_20_raises(self):
        with pytest.raises(InvalidValue):
            make_grade(value=20.1)

    def test_value_below_0_raises(self):
        with pytest.raises(InvalidValue):
            make_grade(value=-1.0)

    def test_update_grade(self):
        g = make_grade(value=10.0)
        g.update(18.5, "Mejoró mucho")
        assert g.value == 18.5
        assert g.comment == "Mejoró mucho"

    def test_update_to_invalid_value_raises(self):
        g = make_grade(value=10.0)
        with pytest.raises(InvalidValue):
            g.update(25.0)

    def test_grade_equality_by_id(self):
        g1 = make_grade()
        g2 = Grade(
            id=g1.id,
            student_id="other",
            course_id="other",
            teacher_id="other",
            value=1.0,
        )
        assert g1 == g2
