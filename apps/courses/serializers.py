from rest_framework import serializers


class CreateCourseSerializer(serializers.Serializer):
    name = serializers.CharField(min_length=2, max_length=255)
    description = serializers.CharField(default="", allow_blank=True)
    teacher_id = serializers.CharField()


class UpdateCourseSerializer(serializers.Serializer):
    name = serializers.CharField(min_length=2, max_length=255, required=False)
    description = serializers.CharField(allow_blank=True, required=False)
    teacher_id = serializers.CharField(required=False)


class EnrollStudentSerializer(serializers.Serializer):
    student_id = serializers.CharField()
