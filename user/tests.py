from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from user.models import User, PasswordResetOTP
from django.utils import timezone
from datetime import timedelta
from rest_framework_simplejwt.tokens import RefreshToken


class UserAPITest(APITestCase):

    def setUp(self):
        # URLs
        self.signup_url = reverse("user:signup")
        self.signin_url = reverse("user:signin")
        self.change_password_url = reverse("user:change-password")
        self.send_otp_url = reverse("user:send-reset-otp")
        self.verify_otp_url = reverse("user:verify-otp")
        self.reset_password_url = reverse("user:reset-password")
        self.logout_url = reverse("user:logout")
        self.logout_all_url = reverse("user:logout-all")

        # Test user
        self.user_data = {
            "name": "Test User",
            "email": "test@example.com",
            "password": "Test@1234"
        }

        self.user = User.objects.create_user(**self.user_data)

        # Try normal sign-in
        response = self.client.post(self.signin_url, {
            "email": self.user_data["email"],
            "password": self.user_data["password"]
        })

        print("SIGNIN RESPONSE (setup):", response.data)

        # Save access token or fallback
        if response.status_code == 200 and "access" in response.data:
            self.access = response.data["access"]
        else:
            # Fallback: generate test token
            refresh = RefreshToken.for_user(self.user)
            self.access = str(refresh.access_token)

    # ---------------------------
    # SIGNUP
    # ---------------------------
    def test_signup(self):
        payload = {
            "name": "New User",
            "email": "newuser@example.com",
            "password": "Password123!"
        }
        response = self.client.post(self.signup_url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("user_id", response.data)

    # ---------------------------
    # SIGNIN
    # ---------------------------
    def test_signin(self):
        response = self.client.post(self.signin_url, {
            "email": self.user_data["email"],
            "password": self.user_data["password"]
        })

        print("SIGNIN RESPONSE (test_signin):", response.data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

    # ---------------------------
    # CHANGE PASSWORD
    # ---------------------------
    def test_change_password(self):

        # Authenticate using Bearer token
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access}")

        response = self.client.put(self.change_password_url, {
            "old_password": self.user_data["password"],
            "new_password": "NewPass123!"
        }, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        # Refresh user from DB
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("NewPass123!"))

    # ---------------------------
    # PASSWORD RESET FLOW
    # ---------------------------
    def test_password_reset_flow(self):

        # Create OTP manually
        PasswordResetOTP.objects.create(
            email=self.user.email,
            otp="123456",
            expires_at=timezone.now() + timedelta(minutes=10)
        )

        # Verify OTP
        verify_payload = {
            "email": self.user.email,
            "otp": "123456"
        }
        response = self.client.post(self.verify_otp_url, verify_payload)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["message"], "OTP verified. You can reset password now.")

        # Reset password
        reset_payload = {
            "email": self.user.email,
            "otp": "123456",
            "new_password": "ResetPass123!"
        }
        response = self.client.post(self.reset_password_url, reset_payload)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["message"], "Password reset successful")

        # Check DB password
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("ResetPass123!"))

    # ---------------------------
    # LOGOUT
    # ---------------------------
    def test_logout(self):

        refresh = RefreshToken.for_user(self.user)

        # Authenticate test user
        self.client.force_authenticate(user=self.user)

        response = self.client.post(self.logout_url, {
            "refresh": str(refresh)
        })

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["message"], "Logged out successfully")
