from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="RoleModel",
            fields=[
                ("id", models.CharField(max_length=36, primary_key=True)),
                ("name", models.CharField(max_length=20, unique=True)),
            ],
            options={"db_table": "roles"},
        ),
        migrations.CreateModel(
            name="UserModel",
            fields=[
                ("id", models.CharField(max_length=36, primary_key=True)),
                ("email", models.EmailField(unique=True, db_index=True)),
                ("full_name", models.CharField(max_length=255)),
                ("hashed_password", models.CharField(max_length=255)),
                ("is_active", models.BooleanField(default=True)),
                (
                    "role",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="users",
                        to="users.rolemodel",
                    ),
                ),
            ],
            options={"db_table": "users"},
        ),
    ]
