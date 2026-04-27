"""Grades app — DRF views."""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from src.contexts.grades.application.commands import AssignGradeCommand, UpdateGradeCommand
from src.contexts.grades.application.queries import (
    GetGradesByStudentQuery, GetGradesByCourseQuery,
    GetGradesByTeacherQuery, GetGradeByIdQuery,
)
from src.contexts.grades.application.dtos import AssignGradeDTO, UpdateGradeDTO
from src.contexts.grades.infrastructure.repositories import DjangoGradeRepository
from src.contexts.courses.infrastructure.repositories import DjangoCourseRepository
from src.contexts.users.infrastructure.repositories import DjangoUserRepository
from src.contexts.users.domain.entities import Permission
from apps.users.permissions import CanWriteGrades, _get_domain_user
from apps.grades.serializers import AssignGradeSerializer, UpdateGradeSerializer


def _grepo(): return DjangoGradeRepository()
def _crepo(): return DjangoCourseRepository()
def _urepo(): return DjangoUserRepository()


class GradeListView(APIView):
    """
    GET  /api/grades/?student_id=&course_id=  — filtered grade list
    POST /api/grades/  — teacher assigns a grade
    """

    def get(self, request):
        domain_user = _get_domain_user(request)
        if not domain_user:
            return Response({"error": "Authentication required."}, status=401)

        student_id = request.query_params.get("student_id")
        course_id = request.query_params.get("course_id")

        role = domain_user.role.name

        if role == "STUDENT":
            # Students can only see their own grades
            if student_id and student_id != domain_user.id:
                return Response({"error": "Forbidden."}, status=403)
            grades = GetGradesByStudentQuery(_grepo()).execute(domain_user.id)

        elif role == "TEACHER":
            if course_id:
                # Validate teacher owns that course
                course = _crepo().find_by_id(course_id)
                if not course or course.teacher_id != domain_user.id:
                    return Response({"error": "Forbidden."}, status=403)
                grades = GetGradesByCourseQuery(_grepo()).execute(course_id)
            elif student_id:
                grades = GetGradesByStudentQuery(_grepo()).execute(student_id)
            else:
                grades = GetGradesByTeacherQuery(_grepo()).execute(domain_user.id)

        else:  # ADMIN
            if course_id:
                grades = GetGradesByCourseQuery(_grepo()).execute(course_id)
            elif student_id:
                grades = GetGradesByStudentQuery(_grepo()).execute(student_id)
            else:
                grades = GetGradesByTeacherQuery(_grepo()).execute(domain_user.id)

        return Response([vars(g) for g in grades])

    def post(self, request):
        perm = CanWriteGrades()
        if not perm.has_permission(request, self):
            return Response({"error": "Forbidden."}, status=403)

        domain_user = _get_domain_user(request)
        ser = AssignGradeSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        dto = AssignGradeDTO(
            student_id=ser.validated_data["student_id"],
            course_id=ser.validated_data["course_id"],
            teacher_id=domain_user.id,
            value=ser.validated_data["value"],
            comment=ser.validated_data.get("comment", ""),
        )
        result = AssignGradeCommand(_grepo(), _crepo(), _urepo()).execute(dto)
        return Response(vars(result), status=status.HTTP_201_CREATED)


class GradeDetailView(APIView):
    """PATCH /api/grades/<id>/ — teacher updates a grade."""

    def patch(self, request, grade_id):
        perm = CanWriteGrades()
        if not perm.has_permission(request, self):
            return Response({"error": "Forbidden."}, status=403)

        domain_user = _get_domain_user(request)
        ser = UpdateGradeSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        dto = UpdateGradeDTO(
            grade_id=grade_id,
            teacher_id=domain_user.id,
            value=ser.validated_data["value"],
            comment=ser.validated_data.get("comment", ""),
        )
        result = UpdateGradeCommand(_grepo()).execute(dto)
        return Response(vars(result))

    def get(self, request, grade_id):
        domain_user = _get_domain_user(request)
        if not domain_user:
            return Response({"error": "Authentication required."}, status=401)
        result = GetGradeByIdQuery(_grepo()).execute(grade_id)
        # Students can only see their own
        if domain_user.role.name == "STUDENT" and result.student_id != domain_user.id:
            return Response({"error": "Forbidden."}, status=403)
        return Response(vars(result))
