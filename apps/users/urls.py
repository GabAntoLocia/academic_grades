from django.urls import path
from apps.users import views

urlpatterns = [
    path("users/", views.UserListView.as_view(), name="user-list"),
    path("users/register/", views.RegisterUserView.as_view(), name="user-register"),
    path("users/me/", views.MeView.as_view(), name="user-me"),
    path("users/<str:user_id>/", views.UserDetailView.as_view(), name="user-detail"),
]
