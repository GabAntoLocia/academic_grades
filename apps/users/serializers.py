"""DRF serializers for the users app."""
from rest_framework import serializers


class RegisterUserSerializer(serializers.Serializer):
    email = serializers.EmailField()
    full_name = serializers.CharField(min_length=2, max_length=255)
    password = serializers.CharField(min_length=6, write_only=True)
    role_name = serializers.ChoiceField(choices=["STUDENT", "TEACHER", "ADMIN"])


class UpdateUserSerializer(serializers.Serializer):
    full_name = serializers.CharField(min_length=2, max_length=255, required=False)
    role_name = serializers.ChoiceField(
        choices=["STUDENT", "TEACHER", "ADMIN"], required=False
    )
    is_active = serializers.BooleanField(required=False)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
