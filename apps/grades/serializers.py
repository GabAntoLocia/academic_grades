from rest_framework import serializers


class AssignGradeSerializer(serializers.Serializer):
    student_id = serializers.CharField()
    course_id = serializers.CharField()
    value = serializers.FloatField(min_value=0.0, max_value=20.0)
    comment = serializers.CharField(default="", allow_blank=True)


class UpdateGradeSerializer(serializers.Serializer):
    value = serializers.FloatField(min_value=0.0, max_value=20.0)
    comment = serializers.CharField(default="", allow_blank=True)
