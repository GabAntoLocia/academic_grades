"""
Users context — domain entities.

IAM analogy
-----------
Permission  →  atomic capability string  (e.g. "grade:write")
Role        →  "casco" that groups permissions (STUDENT | TEACHER | ADMIN)
User        →  identity that *assumes* exactly one Role

A user does NOT *own* permissions directly.
Guards check permissions, not role names, keeping the domain open/closed.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum
from typing import FrozenSet

from src.shared.domain import Entity, generate_id
from src.contexts.users.domain.value_objects import Email, FullName, HashedPassword


# ── 1. Permissions ──────────────────────────────────────────────────────────

class Permission(str, Enum):
    # Grades
    GRADE_READ_OWN  = "grade:read:own"   # student sees own grades
    GRADE_READ_ALL  = "grade:read:all"   # teacher sees students' grades
    GRADE_WRITE     = "grade:write"      # teacher creates / updates grades
    # Courses
    COURSE_READ     = "course:read"      # every authenticated user
    COURSE_MANAGE   = "course:manage"    # admin CRUD on courses
    # Users
    USER_MANAGE     = "user:manage"      # admin registers & assigns
    USER_READ_SELF  = "user:read:self"   # everyone reads own profile


# ── 2. Role (the "casco") ───────────────────────────────────────────────────

_ROLE_PERMISSIONS: dict[str, FrozenSet[Permission]] = {
    "STUDENT": frozenset({
        Permission.GRADE_READ_OWN,
        Permission.COURSE_READ,
        Permission.USER_READ_SELF,
    }),
    "TEACHER": frozenset({
        Permission.GRADE_READ_ALL,
        Permission.GRADE_WRITE,
        Permission.COURSE_READ,
        Permission.USER_READ_SELF,
    }),
    "ADMIN": frozenset({
        Permission.GRADE_READ_OWN,
        Permission.GRADE_READ_ALL,
        Permission.GRADE_WRITE,
        Permission.COURSE_READ,
        Permission.COURSE_MANAGE,
        Permission.USER_MANAGE,
        Permission.USER_READ_SELF,
    }),
}

VALID_ROLE_NAMES = frozenset(_ROLE_PERMISSIONS.keys())


@dataclass(eq=False)
class Role(Entity):
    id: str
    name: str  # "STUDENT" | "TEACHER" | "ADMIN"

    @property
    def permissions(self) -> FrozenSet[Permission]:
        return _ROLE_PERMISSIONS.get(self.name, frozenset())

    def has_permission(self, permission: Permission) -> bool:
        return permission in self.permissions

    # convenience factories
    @classmethod
    def student(cls) -> "Role":
        return cls(id=generate_id(), name="STUDENT")

    @classmethod
    def teacher(cls) -> "Role":
        return cls(id=generate_id(), name="TEACHER")

    @classmethod
    def admin(cls) -> "Role":
        return cls(id=generate_id(), name="ADMIN")


# ── 3. User ──────────────────────────────────────────────────────────────────

@dataclass(eq=False)
class User(Entity):
    id: str
    email: Email
    full_name: FullName
    hashed_password: HashedPassword
    role: Role
    is_active: bool = True

    # ── behaviour ──

    def can(self, permission: Permission) -> bool:
        """True if the assumed role grants the given permission AND user is active."""
        return self.is_active and self.role.has_permission(permission)

    def assume_role(self, new_role: Role) -> None:
        """Swap the casco. Only Admin application services should call this."""
        self.role = new_role

    def deactivate(self) -> None:
        self.is_active = False

    def activate(self) -> None:
        self.is_active = True

    # ── factory ──

    @classmethod
    def create(
        cls,
        email: str,
        full_name: str,
        hashed_password: str,
        role_name: str,
    ) -> "User":
        from src.shared.exceptions import InvalidValue
        role_name = role_name.upper()
        if role_name not in VALID_ROLE_NAMES:
            raise InvalidValue(f"Role '{role_name}' is not valid. Choose from {VALID_ROLE_NAMES}.")
        return cls(
            id=generate_id(),
            email=Email(email),
            full_name=FullName(full_name),
            hashed_password=HashedPassword(hashed_password),
            role=Role(id=generate_id(), name=role_name),
        )
