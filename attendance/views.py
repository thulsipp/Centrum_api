from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from django.utils import timezone
from .serializers import AttendanceHistorySerializer
from .models import Attendance

from company.models import Company

GEOFENCE_RADIUS = 100  # meters
import math


#---------Distance Calculation-----------------------
def calculate_distance(lat1, lon1, lat2, lon2):
    EARTH_RADIUS = 6371000  # meters

    lat1 = math.radians(float(lat1))
    lat2 = math.radians(float(lat2))
    d_lat = math.radians(float(lat2) - float(lat1))
    d_lon = math.radians(float(lon2) - float(lon1))

    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin(d_lon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS * c

#-----------Attendance checkin------------------------
class AttendanceCheckInView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        company = Company.objects.first()

        lat = request.data.get("latitude")
        lon = request.data.get("longitude")
        address = request.data.get("address")
        photo = request.FILES.get("photo")

        if not lat or not lon:
            return Response({"error": "Latitude and longitude are required"}, status=400)

        try:
            lat = float(lat)
            lon = float(lon)
        except ValueError:
            return Response({"error": "Invalid latitude or longitude"}, status=400)

        distance = calculate_distance(lat, lon, company.latitude, company.longitude)

        if distance > GEOFENCE_RADIUS:
            return Response({
                "error": "You are outside the allowed attendance location.",
                "distance_meters": round(distance, 2)
            }, status=403)

        # create attendance record
        attendance = Attendance.objects.create(
            user=user,
            check_in=timezone.now(),
            check_in_lat=lat,
            check_in_long=lon,
            check_in_address=address,
            check_in_photo=photo
        )

        return Response({
            "message": "Check-In Successful",
            "distance_from_company_meters": round(distance, 2),
            "photo_url": request.build_absolute_uri(attendance.check_in_photo.url)
                if attendance.check_in_photo else None
        }, status=201)


#-----------Attendance checkout------------------------
class AttendanceCheckOutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        company = Company.objects.first()

        try:
            attendance = Attendance.objects.filter(
                user=user, check_out__isnull=True
            ).latest("id")
        except Attendance.DoesNotExist:
            return Response({"error": "No active check-in found"}, status=400)

        lat = request.data.get("latitude")
        lon = request.data.get("longitude")
        address = request.data.get("address")
        photo = request.FILES.get("photo")

        try:
            lat = float(lat)
            lon = float(lon)
        except:
            return Response({"error": "Invalid latitude/longitude"}, status=400)

        distance = calculate_distance(lat, lon, company.latitude, company.longitude)

        if distance > GEOFENCE_RADIUS:
            return Response({
                "error": "You are outside the allowed attendance location.",
                "distance_meters": round(distance, 2)
            }, status=403)

        attendance.check_out = timezone.now()
        attendance.check_out_lat = lat
        attendance.check_out_long = lon
        attendance.check_out_address = address

        if photo:
            attendance.check_out_photo = photo

        attendance.save()

        return Response({
            "message": "Check-Out Successful",
            "distance_from_company_meters": round(distance, 2),
            "photo_url": request.build_absolute_uri(attendance.check_out_photo.url)
                if attendance.check_out_photo else None
        }, status=200)

#-----------Attendance History------------------------
class AttendanceHistoryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        
        # Get user attendance ordered by latest first
        attendance_records = Attendance.objects.filter(user=user).order_by("-id")

        serializer = AttendanceHistorySerializer(attendance_records, many=True)

        return Response({
            "message": "Attendance history fetched successfully",
            "count": attendance_records.count(),
            "data": serializer.data
        }, status=200)

