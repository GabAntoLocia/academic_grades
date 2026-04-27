"""Root URL configuration."""
from django.urls import path, include
from rest_framework_simplejwt.views import TokenRefreshView
from apps.users.auth import EmailTokenObtainPairView

urlpatterns = [
    # Auth
    path("api/v1/auth/login/", EmailTokenObtainPairView.as_view(), name="token_obtain"),
    path("api/v1/auth/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    # Bounded contexts
    path("api/v1/", include("apps.users.urls")),
    path("api/v1/", include("apps.courses.urls")),
    path("api/v1/", include("apps.grades.urls")),
]
