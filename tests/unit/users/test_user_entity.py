"""Unit tests for User and Role domain entities."""
import pytest
from src.contexts.users.domain.entities import User, Role, Permission, VALID_ROLE_NAMES
from src.contexts.users.domain.value_objects import Email, FullName, HashedPassword
from src.shared.domain import generate_id
from src.shared.exceptions import InvalidValue


def make_user(role_name="STUDENT") -> User:
    return User.create(
        email="test@example.com",
        full_name="Test User",
        hashed_password="hashed_pw",
        role_name=role_name,
    )


class TestRole:

    def test_student_role_has_correct_permissions(self):
        role = Role.student()
        assert role.has_permission(Permission.GRADE_READ_OWN)
        assert role.has_permission(Permission.COURSE_READ)
        assert not role.has_permission(Permission.GRADE_WRITE)
        assert not role.has_permission(Permission.COURSE_MANAGE)
        assert not role.has_permission(Permission.USER_MANAGE)

    def test_teacher_role_has_correct_permissions(self):
        role = Role.teacher()
        assert role.has_permission(Permission.GRADE_WRITE)
        assert role.has_permission(Permission.GRADE_READ_ALL)
        assert not role.has_permission(Permission.COURSE_MANAGE)
        assert not role.has_permission(Permission.USER_MANAGE)

    def test_admin_role_has_all_permissions(self):
        role = Role.admin()
        for perm in Permission:
            assert role.has_permission(perm), f"Admin should have {perm}"

    def test_roles_are_not_equal_across_types(self):
        student = Role.student()
        teacher = Role.teacher()
        assert student != teacher


class TestUser:

    def test_create_user_with_valid_data(self):
        user = make_user("TEACHER")
        assert str(user.email) == "test@example.com"
        assert user.role.name == "TEACHER"
        assert user.is_active is True

    def test_create_user_with_invalid_role_raises(self):
        with pytest.raises(InvalidValue):
            make_user("SUPERUSER")

    def test_can_returns_true_for_valid_permission(self):
        student = make_user("STUDENT")
        assert student.can(Permission.GRADE_READ_OWN)
        assert student.can(Permission.COURSE_READ)

    def test_can_returns_false_for_missing_permission(self):
        student = make_user("STUDENT")
        assert not student.can(Permission.GRADE_WRITE)
        assert not student.can(Permission.COURSE_MANAGE)

    def test_inactive_user_cannot_do_anything(self):
        user = make_user("ADMIN")
        user.deactivate()
        for perm in Permission:
            assert not user.can(perm)

    def test_assume_role_swaps_casco(self):
        user = make_user("STUDENT")
        assert not user.can(Permission.GRADE_WRITE)
        user.assume_role(Role.teacher())
        assert user.can(Permission.GRADE_WRITE)
        assert not user.can(Permission.COURSE_MANAGE)

    def test_user_equality_by_id(self):
        u1 = make_user()
        u2 = User(
            id=u1.id,
            email=Email("other@example.com"),
            full_name=FullName("Other"),
            hashed_password=HashedPassword("pw"),
            role=Role.admin(),
        )
        assert u1 == u2  # same id → same entity

    def test_users_with_different_ids_are_not_equal(self):
        u1 = make_user()
        u2 = make_user()
        assert u1 != u2
