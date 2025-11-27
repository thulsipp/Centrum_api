from django.urls import reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from company.models import Company
from attendance.models import Attendance
import io
from PIL import Image

User = get_user_model()


def generate_test_image():
    file = io.BytesIO()
    image = Image.new("RGB", (100, 100), "blue")
    image.save(file, "JPEG")
    file.seek(0)
    return SimpleUploadedFile("test.jpg", file.read(), content_type="image/jpeg")


class AttendanceTests(APITestCase):

    def setUp(self):
        # Create user
        self.user = User.objects.create_user(
            name="Test User",
            email="test@example.com",
            password="Test@1234"
        )

        # Create company location
        self.company = Company.objects.create(
            name="Test Company",
            address="Test Address",
            latitude=12.9715987,
            longitude=77.5945660
        )

        # Login user
        signin_url = reverse("user:signin")
        res = self.client.post(signin_url, {
            "email": "test@example.com",
            "password": "Test@1234"
        })

        self.access = res.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access}")

        # attendance URLs
        self.checkin_url = reverse("attendance-checkin")
        self.checkout_url = reverse("attendance-checkout")
        self.history_url = reverse("attendance-history")

        # Valid location (inside geofence)
        self.valid_lat = 12.9715000
        self.valid_long = 77.5945000

        # Outside geofence (>100m)
        self.invalid_lat = 12.9610000
        self.invalid_long = 77.6000000

    # ----------------------------------------

    def test_check_in_success(self):
        image = generate_test_image()

        payload = {
            "latitude": self.valid_lat,
            "longitude": self.valid_long,
            "address": "Test Location",
            "photo": image,
        }

        response = self.client.post(self.checkin_url, payload, format="multipart")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("message", response.data)
        self.assertIn("photo_url", response.data)

    # ----------------------------------------

    def test_check_in_outside_geofence(self):
        payload = {
            "latitude": self.invalid_lat,
            "longitude": self.invalid_long,
            "address": "Far away"
        }

        response = self.client.post(self.checkin_url, payload)

        self.assertEqual(response.status_code, 403)
        self.assertIn("error", response.data)

    # ----------------------------------------

    def test_check_out_success(self):
        # First do check-in
        Attendance.objects.create(
            user=self.user,
            check_in=timezone.now(),
            check_in_lat=self.valid_lat,
            check_in_long=self.valid_long,
        )

        image = generate_test_image()

        payload = {
            "latitude": self.valid_lat,
            "longitude": self.valid_long,
            "address": "Same Location",
            "photo": image,
        }

        response = self.client.post(self.checkout_url, payload, format="multipart")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("message", response.data)

    # ----------------------------------------

    def test_check_out_without_checkin(self):
        response = self.client.post(self.checkout_url, {})

        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.data)

    # ----------------------------------------

    def test_attendance_history(self):
        Attendance.objects.create(
            user=self.user,
            check_in=timezone.now(),
            check_in_lat=self.valid_lat,
            check_in_long=self.valid_long,
        )

        response = self.client.get(self.history_url)

        self.assertEqual(response.status_code, 200)
        self.assertIn("data", response.data)
        self.assertGreaterEqual(response.data["count"], 1)
