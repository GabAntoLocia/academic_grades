from django.urls import path
from apps.grades import views

urlpatterns = [
    path("grades/", views.GradeListView.as_view(), name="grade-list"),
    path("grades/<str:grade_id>/", views.GradeDetailView.as_view(), name="grade-detail"),
]
