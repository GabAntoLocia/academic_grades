"""Users context — Data Transfer Objects (application boundary)."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class RegisterUserDTO:
    email: str
    full_name: str
    password: str
    role_name: str  # "STUDENT" | "TEACHER" | "ADMIN"


@dataclass
class UpdateUserDTO:
    user_id: str
    full_name: Optional[str] = None
    role_name: Optional[str] = None
    is_active: Optional[bool] = None


@dataclass
class UserResponseDTO:
    id: str
    email: str
    full_name: str
    role: str
    permissions: list[str]
    is_active: bool

    @classmethod
    def from_domain(cls, user) -> "UserResponseDTO":
        return cls(
            id=user.id,
            email=str(user.email),
            full_name=str(user.full_name),
            role=user.role.name,
            permissions=[p.value for p in user.role.permissions],
            is_active=user.is_active,
        )
