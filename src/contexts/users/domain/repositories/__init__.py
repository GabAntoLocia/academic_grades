"""Users context — repository port (interface)."""
from abc import ABC, abstractmethod
from typing import Optional
from src.contexts.users.domain.entities import User


class UserRepository(ABC):

    @abstractmethod
    def save(self, user: User) -> None: ...

    @abstractmethod
    def find_by_id(self, user_id: str) -> Optional[User]: ...

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]: ...

    @abstractmethod
    def find_all(self) -> list[User]: ...

    @abstractmethod
    def find_by_role(self, role_name: str) -> list[User]: ...

    @abstractmethod
    def delete(self, user_id: str) -> None: ...
