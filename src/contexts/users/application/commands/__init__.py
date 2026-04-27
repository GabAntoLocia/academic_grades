"""Users context — application commands (write side)."""
from src.shared.infrastructure import pwd_hasher
from src.contexts.users.domain.entities import User, VALID_ROLE_NAMES
from src.contexts.users.domain.repositories import UserRepository
from src.contexts.users.application.dtos import RegisterUserDTO, UpdateUserDTO, UserResponseDTO
from src.shared.exceptions import DuplicateEntity, EntityNotFound, InvalidValue


class RegisterUserCommand:
    """Creates a new user with a given role (casco)."""

    def __init__(self, repo: UserRepository):
        self._repo = repo

    def execute(self, dto: RegisterUserDTO) -> UserResponseDTO:
        if self._repo.find_by_email(dto.email):
            raise DuplicateEntity("User", "email", dto.email)

        hashed = pwd_hasher.hash(dto.password)
        user = User.create(
            email=dto.email,
            full_name=dto.full_name,
            hashed_password=hashed,
            role_name=dto.role_name,
        )
        self._repo.save(user)
        return UserResponseDTO.from_domain(user)


class UpdateUserCommand:
    """Admin can update full_name, role (casco swap), or active status."""

    def __init__(self, repo: UserRepository):
        self._repo = repo

    def execute(self, dto: UpdateUserDTO) -> UserResponseDTO:
        user = self._repo.find_by_id(dto.user_id)
        if not user:
            raise EntityNotFound("User", dto.user_id)

        if dto.full_name:
            from src.contexts.users.domain.value_objects import FullName
            user.full_name = FullName(dto.full_name)

        if dto.role_name:
            from src.contexts.users.domain.entities import Role
            from src.shared.domain import generate_id
            rn = dto.role_name.upper()
            if rn not in VALID_ROLE_NAMES:
                raise InvalidValue(f"Role '{rn}' is not valid. Choose from {VALID_ROLE_NAMES}.")
            user.assume_role(Role(id=generate_id(), name=rn))

        if dto.is_active is not None:
            user.is_active = dto.is_active

        self._repo.save(user)
        return UserResponseDTO.from_domain(user)


class DeleteUserCommand:
    def __init__(self, repo: UserRepository):
        self._repo = repo

    def execute(self, user_id: str) -> None:
        if not self._repo.find_by_id(user_id):
            raise EntityNotFound("User", user_id)
        self._repo.delete(user_id)
