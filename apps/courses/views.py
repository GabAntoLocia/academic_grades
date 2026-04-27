"""Courses app — DRF views."""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from src.contexts.courses.application.commands import (
    CreateCourseCommand, UpdateCourseCommand,
    EnrollStudentCommand, UnenrollStudentCommand, DeleteCourseCommand,
)
from src.contexts.courses.application.queries import (
    GetCourseByIdQuery, GetAllCoursesQuery,
    GetCoursesByTeacherQuery, GetCoursesByStudentQuery,
)
from src.contexts.courses.application.dtos import (
    CreateCourseDTO, UpdateCourseDTO, EnrollStudentDTO,
)
from src.contexts.courses.infrastructure.repositories import DjangoCourseRepository
from src.contexts.users.infrastructure.repositories import DjangoUserRepository
from apps.users.permissions import CanManageCourses, _get_domain_user
from apps.courses.serializers import (
    CreateCourseSerializer, UpdateCourseSerializer, EnrollStudentSerializer,
)


def _crepo():
    return DjangoCourseRepository()

def _urepo():
    return DjangoUserRepository()


class CourseListView(APIView):
    """
    GET  /api/courses/  — list courses (filtered by role automatically)
    POST /api/courses/  — admin creates a course
    """

    def get(self, request):
        domain_user = _get_domain_user(request)
        if not domain_user:
            return Response({"error": "Authentication required."}, status=401)

        role = domain_user.role.name
        if role == "STUDENT":
            courses = GetCoursesByStudentQuery(_crepo()).execute(domain_user.id)
        elif role == "TEACHER":
            courses = GetCoursesByTeacherQuery(_crepo()).execute(domain_user.id)
        else:  # ADMIN
            courses = GetAllCoursesQuery(_crepo()).execute()

        return Response([vars(c) for c in courses])

    def post(self, request):
        perm = CanManageCourses()
        if not perm.has_permission(request, self):
            return Response({"error": "Forbidden."}, status=403)

        ser = CreateCourseSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        cmd = CreateCourseCommand(_crepo(), _urepo())
        result = cmd.execute(CreateCourseDTO(**ser.validated_data))
        return Response(vars(result), status=status.HTTP_201_CREATED)


class CourseDetailView(APIView):
    """GET/PATCH/DELETE /api/courses/<id>/"""

    def get(self, request, course_id):
        result = GetCourseByIdQuery(_crepo()).execute(course_id)
        return Response(vars(result))

    def patch(self, request, course_id):
        perm = CanManageCourses()
        if not perm.has_permission(request, self):
            return Response({"error": "Forbidden."}, status=403)
        ser = UpdateCourseSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        dto = UpdateCourseDTO(course_id=course_id, **ser.validated_data)
        result = UpdateCourseCommand(_crepo(), _urepo()).execute(dto)
        return Response(vars(result))

    def delete(self, request, course_id):
        perm = CanManageCourses()
        if not perm.has_permission(request, self):
            return Response({"error": "Forbidden."}, status=403)
        DeleteCourseCommand(_crepo()).execute(course_id)
        return Response(status=status.HTTP_204_NO_CONTENT)


class EnrollStudentView(APIView):
    """POST /api/courses/<id>/enroll/  — admin enrolls a student"""
    permission_classes = [CanManageCourses]

    def post(self, request, course_id):
        ser = EnrollStudentSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        dto = EnrollStudentDTO(course_id=course_id, student_id=ser.validated_data["student_id"])
        result = EnrollStudentCommand(_crepo(), _urepo()).execute(dto)
        return Response(vars(result))


class UnenrollStudentView(APIView):
    """DELETE /api/courses/<id>/enroll/  — admin unenrolls a student"""
    permission_classes = [CanManageCourses]

    def delete(self, request, course_id):
        ser = EnrollStudentSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        dto = EnrollStudentDTO(course_id=course_id, student_id=ser.validated_data["student_id"])
        result = UnenrollStudentCommand(_crepo(), _urepo()).execute(dto)
        return Response(vars(result))
