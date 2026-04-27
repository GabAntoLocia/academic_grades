from django.urls import path
from apps.courses import views

urlpatterns = [
    path("courses/", views.CourseListView.as_view(), name="course-list"),
    path("courses/<str:course_id>/", views.CourseDetailView.as_view(), name="course-detail"),
    path("courses/<str:course_id>/enroll/", views.EnrollStudentView.as_view(), name="course-enroll"),
    path("courses/<str:course_id>/unenroll/", views.UnenrollStudentView.as_view(), name="course-unenroll"),
]
