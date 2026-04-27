"""
Custom Django authentication backend.
Authenticates against our UserModel using email + bcrypt password,
and maps the domain User.id as the Django user pk for JWT.
"""
from django.contrib.auth.backends import BaseBackend
from src.shared.infrastructure import pwd_hasher


class _FakeUser:
    """Minimal object SimpleJWT needs to issue a token."""
    is_authenticated = True
    is_active = True

    def __init__(self, pk):
        self.pk = pk
        self.id = pk


class EmailPasswordBackend(BaseBackend):
    def authenticate(self, request, email=None, password=None, **kwargs):
        from apps.users.models import UserModel
        try:
            user_model = UserModel.objects.select_related("role").get(email=email)
        except UserModel.DoesNotExist:
            return None

        if not user_model.is_active:
            return None
        if not pwd_hasher.verify(password, user_model.hashed_password):
            return None

        return _FakeUser(pk=user_model.id)

    def get_user(self, user_id):
        from apps.users.models import UserModel
        try:
            m = UserModel.objects.get(id=user_id)
            return _FakeUser(pk=m.id)
        except UserModel.DoesNotExist:
            return None


class CustomJWTAuthentication:
    """
    Drop-in replacement for JWTAuthentication that resolves user_id (UUID)
    against our UserModel instead of Django's auth.User.
    All simplejwt imports are lazy to avoid circular imports at startup.
    """

    def authenticate(self, request):
        from rest_framework_simplejwt.authentication import JWTAuthentication
        jwt_auth = JWTAuthentication()
        header = jwt_auth.get_header(request)
        if header is None:
            return None
        raw_token = jwt_auth.get_raw_token(header)
        if raw_token is None:
            return None
        validated_token = jwt_auth.get_validated_token(raw_token)
        user_id = validated_token.get("user_id")
        if not user_id:
            return None
        from apps.users.models import UserModel
        try:
            m = UserModel.objects.get(id=str(user_id))
        except UserModel.DoesNotExist:
            return None
        if not m.is_active:
            return None
        return (_FakeUser(pk=m.id), validated_token)

