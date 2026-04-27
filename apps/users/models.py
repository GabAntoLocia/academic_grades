"""
Django ORM models — Users context.
These are pure infrastructure; domain logic lives in src/contexts/users/domain.
"""
from django.db import models


class RoleModel(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    name = models.CharField(max_length=20, unique=True)  # STUDENT | TEACHER | ADMIN

    class Meta:
        db_table = "roles"

    def __str__(self):
        return self.name


class UserModel(models.Model):
    id = models.CharField(max_length=36, primary_key=True)
    email = models.EmailField(unique=True, db_index=True)
    full_name = models.CharField(max_length=255)
    hashed_password = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    role = models.ForeignKey(RoleModel, on_delete=models.PROTECT, related_name="users")

    class Meta:
        db_table = "users"

    def __str__(self):
        return f"{self.full_name} <{self.email}>"
