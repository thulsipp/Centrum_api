from rest_framework import serializers
from .models import Attendance


class AttendanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = "__all__"
        read_only_fields = ("user", "created_at")

class AttendanceCheckInSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = ["latitude", "longitude", "address", "photo"]

class AttendanceCheckOutSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = ['check_out_photo']

class AttendanceHistorySerializer(serializers.ModelSerializer):
    check_in_photo_url = serializers.SerializerMethodField()
    check_out_photo_url = serializers.SerializerMethodField()

    class Meta:
        model = Attendance
        fields = [
            "id",
            "check_in",
            "check_in_lat",
            "check_in_long",
            "check_in_address",
            "check_out",
            "check_out_lat",
            "check_out_long",
            "check_out_address",
            "check_in_photo_url",
            "check_out_photo_url",
            "created_at",
        ]

    def get_check_in_photo_url(self, obj):
        request = self.context.get("request")
        if obj.check_in_photo:
            if request:
                return request.build_absolute_uri(obj.check_in_photo.url)
            return obj.check_in_photo.url
        return None

    def get_check_out_photo_url(self, obj):
        request = self.context.get("request")
        if obj.check_out_photo:
            if request:
                return request.build_absolute_uri(obj.check_out_photo.url)
            return obj.check_out_photo.url
        return None