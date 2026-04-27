"""Users context — application queries (read side)."""
from src.contexts.users.domain.repositories import UserRepository
from src.contexts.users.application.dtos import UserResponseDTO
from src.shared.exceptions import EntityNotFound


class GetUserByIdQuery:
    def __init__(self, repo: UserRepository):
        self._repo = repo

    def execute(self, user_id: str) -> UserResponseDTO:
        user = self._repo.find_by_id(user_id)
        if not user:
            raise EntityNotFound("User", user_id)
        return UserResponseDTO.from_domain(user)


class GetAllUsersQuery:
    def __init__(self, repo: UserRepository):
        self._repo = repo

    def execute(self) -> list[UserResponseDTO]:
        return [UserResponseDTO.from_domain(u) for u in self._repo.find_all()]


class GetUsersByRoleQuery:
    def __init__(self, repo: UserRepository):
        self._repo = repo

    def execute(self, role_name: str) -> list[UserResponseDTO]:
        return [UserResponseDTO.from_domain(u) for u in self._repo.find_by_role(role_name)]
