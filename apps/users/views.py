"""Users app — DRF views."""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from src.contexts.users.application.commands import (
    RegisterUserCommand, UpdateUserCommand, DeleteUserCommand,
)
from src.contexts.users.application.queries import (
    GetUserByIdQuery, GetAllUsersQuery, GetUsersByRoleQuery,
)
from src.contexts.users.application.dtos import RegisterUserDTO, UpdateUserDTO
from src.contexts.users.infrastructure.repositories import DjangoUserRepository
from apps.users.serializers import RegisterUserSerializer, UpdateUserSerializer
from apps.users.permissions import CanManageUsers, _get_domain_user


def _repo():
    return DjangoUserRepository()


class RegisterUserView(APIView):
    """POST /api/users/ — Admin registers any user."""
    permission_classes = [CanManageUsers]

    def post(self, request):
        ser = RegisterUserSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        cmd = RegisterUserCommand(_repo())
        result = cmd.execute(RegisterUserDTO(**ser.validated_data))
        return Response(vars(result), status=status.HTTP_201_CREATED)


class UserListView(APIView):
    """GET /api/users/ — Admin lists all users."""
    permission_classes = [CanManageUsers]

    def get(self, request):
        role_filter = request.query_params.get("role")
        if role_filter:
            result = GetUsersByRoleQuery(_repo()).execute(role_filter)
        else:
            result = GetAllUsersQuery(_repo()).execute()
        return Response([vars(u) for u in result])


class UserDetailView(APIView):
    """GET/PATCH/DELETE /api/users/<id>/"""

    def get_permissions(self):
        if self.request.method == "GET":
            return []  # authenticated check below
        return [CanManageUsers()]

    def get(self, request, user_id):
        domain_user = _get_domain_user(request)
        if not domain_user:
            return Response({"error": "Authentication required."}, status=401)
        # Users can read their own profile; admins can read anyone's
        from src.contexts.users.domain.entities import Permission
        if domain_user.id != user_id and not domain_user.can(Permission.USER_MANAGE):
            return Response({"error": "Forbidden."}, status=403)
        result = GetUserByIdQuery(_repo()).execute(user_id)
        return Response(vars(result))

    def patch(self, request, user_id):
        ser = UpdateUserSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        dto = UpdateUserDTO(user_id=user_id, **ser.validated_data)
        result = UpdateUserCommand(_repo()).execute(dto)
        return Response(vars(result))

    def delete(self, request, user_id):
        DeleteUserCommand(_repo()).execute(user_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    """GET /api/users/me/ — returns the authenticated user's own profile."""

    def get(self, request):
        domain_user = _get_domain_user(request)
        if not domain_user:
            return Response({"error": "Not authenticated."}, status=401)
        result = GetUserByIdQuery(_repo()).execute(domain_user.id)
        return Response(vars(result))
