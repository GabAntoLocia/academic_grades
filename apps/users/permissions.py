"""
DRF permission classes backed by domain Permission enum.
Guards check *permissions*, not role names — true to the IAM casco model.
"""
from rest_framework.permissions import BasePermission
from src.contexts.users.domain.entities import Permission
from src.contexts.users.infrastructure.repositories import DjangoUserRepository


def _get_domain_user(request):
    """Resolve the JWT user_id to a domain User object."""
    if not request.user or not request.user.is_authenticated:
        return None
    repo = DjangoUserRepository()
    # SimpleJWT stores the user pk in request.user.id —
    # but we use our own UUID stored in UserModel.id via the custom backend.
    return repo.find_by_id(str(request.user.pk))


class HasPermission(BasePermission):
    """Base class — subclasses declare `required_permission`."""
    required_permission: Permission = None  # type: ignore[assignment]

    def has_permission(self, request, view):
        user = _get_domain_user(request)
        return user is not None and user.can(self.required_permission)


class CanManageUsers(HasPermission):
    required_permission = Permission.USER_MANAGE


class CanReadAllGrades(HasPermission):
    required_permission = Permission.GRADE_READ_ALL


class CanWriteGrades(HasPermission):
    required_permission = Permission.GRADE_WRITE


class CanManageCourses(HasPermission):
    required_permission = Permission.COURSE_MANAGE


class CanReadOwnGrades(HasPermission):
    required_permission = Permission.GRADE_READ_OWN
