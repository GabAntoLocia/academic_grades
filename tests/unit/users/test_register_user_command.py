"""Unit tests for RegisterUserCommand using an in-memory repository."""
import pytest
from typing import Optional

from src.contexts.users.domain.entities import User
from src.contexts.users.domain.repositories import UserRepository
from src.contexts.users.application.commands import RegisterUserCommand
from src.contexts.users.application.dtos import RegisterUserDTO
from src.shared.exceptions import DuplicateEntity, InvalidValue


class InMemoryUserRepository(UserRepository):
    """Fake repository — no database, no Django."""

    def __init__(self):
        self._store: dict[str, User] = {}

    def save(self, user: User) -> None:
        self._store[user.id] = user

    def find_by_id(self, user_id: str) -> Optional[User]:
        return self._store.get(user_id)

    def find_by_email(self, email: str) -> Optional[User]:
        return next((u for u in self._store.values() if str(u.email) == email), None)

    def find_all(self) -> list[User]:
        return list(self._store.values())

    def find_by_role(self, role_name: str) -> list[User]:
        return [u for u in self._store.values() if u.role.name == role_name]

    def delete(self, user_id: str) -> None:
        self._store.pop(user_id, None)


@pytest.fixture
def repo():
    return InMemoryUserRepository()


@pytest.fixture
def command(repo):
    return RegisterUserCommand(repo)


class TestRegisterUserCommand:

    def test_registers_student_successfully(self, command, repo):
        dto = RegisterUserDTO(
            email="ana@school.com",
            full_name="Ana Torres",
            password="secret123",
            role_name="STUDENT",
        )
        result = command.execute(dto)
        assert result.email == "ana@school.com"
        assert result.role == "STUDENT"
        assert result.is_active is True
        assert len(repo.find_all()) == 1

    def test_registers_teacher_successfully(self, command):
        dto = RegisterUserDTO(
            email="prof@school.com",
            full_name="Prof García",
            password="secret123",
            role_name="TEACHER",
        )
        result = command.execute(dto)
        assert result.role == "TEACHER"
        assert "grade:write" in result.permissions

    def test_duplicate_email_raises(self, command):
        dto = RegisterUserDTO(
            email="dup@school.com",
            full_name="User One",
            password="pass",
            role_name="STUDENT",
        )
        command.execute(dto)
        with pytest.raises(DuplicateEntity):
            command.execute(dto)

    def test_invalid_role_raises(self, command):
        dto = RegisterUserDTO(
            email="x@school.com",
            full_name="User X",
            password="pass",
            role_name="SUPERADMIN",
        )
        with pytest.raises(InvalidValue):
            command.execute(dto)

    def test_password_is_hashed_not_stored_plain(self, command, repo):
        dto = RegisterUserDTO(
            email="sec@school.com",
            full_name="Secure User",
            password="plaintext",
            role_name="STUDENT",
        )
        command.execute(dto)
        user = repo.find_by_email("sec@school.com")
        assert str(user.hashed_password) != "plaintext"
        assert str(user.hashed_password).startswith("$pbkdf2-sha256$")
