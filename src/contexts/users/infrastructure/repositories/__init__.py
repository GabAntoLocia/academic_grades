"""Users context — Django ORM repository (adapter)."""
from typing import Optional

from src.contexts.users.domain.entities import User, Role
from src.contexts.users.domain.repositories import UserRepository
from src.contexts.users.domain.value_objects import Email, FullName, HashedPassword


class DjangoUserRepository(UserRepository):

    def save(self, user: User) -> None:
        from apps.users.models import RoleModel, UserModel

        role_obj, _ = RoleModel.objects.get_or_create(
            name=user.role.name,
            defaults={"id": user.role.id},
        )
        user.role.id = role_obj.id  # type: ignore[misc]

        UserModel.objects.update_or_create(
            id=user.id,
            defaults={
                "email": str(user.email),
                "full_name": str(user.full_name),
                "hashed_password": str(user.hashed_password),
                "is_active": user.is_active,
                "role": role_obj,
            },
        )

    def find_by_id(self, user_id: str) -> Optional[User]:
        from apps.users.models import UserModel
        try:
            return self._to_domain(UserModel.objects.select_related("role").get(id=user_id))
        except UserModel.DoesNotExist:
            return None

    def find_by_email(self, email: str) -> Optional[User]:
        from apps.users.models import UserModel
        try:
            return self._to_domain(UserModel.objects.select_related("role").get(email=email))
        except UserModel.DoesNotExist:
            return None

    def find_all(self) -> list[User]:
        from apps.users.models import UserModel
        return [self._to_domain(m) for m in UserModel.objects.select_related("role").all()]

    def find_by_role(self, role_name: str) -> list[User]:
        from apps.users.models import UserModel
        return [
            self._to_domain(m)
            for m in UserModel.objects.select_related("role").filter(role__name=role_name.upper())
        ]

    def delete(self, user_id: str) -> None:
        from apps.users.models import UserModel
        UserModel.objects.filter(id=user_id).delete()

    @staticmethod
    def _to_domain(model) -> User:
        return User(
            id=model.id,
            email=Email(model.email),
            full_name=FullName(model.full_name),
            hashed_password=HashedPassword(model.hashed_password),
            role=Role(id=model.role.id, name=model.role.name),
            is_active=model.is_active,
        )
