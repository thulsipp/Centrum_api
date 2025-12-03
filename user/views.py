from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny,IsAuthenticated
from user.serializers import (SignUpSerializer,
                              SignInSerializer,
                              ChangePasswordSerializer,
                              ResetPasswordSerializer)
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from rest_framework_simplejwt.tokens import RefreshToken
from user.models import User
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from django.utils import timezone
from datetime import timedelta
from .models import PasswordResetOTP
from django.core.mail import send_mail
from .serializers import SendOTPSerializer, VerifyOTPSerializer
from rest_framework_simplejwt.token_blacklist.models import OutstandingToken, BlacklistedToken
from user.tasks import send_repeated_mail

# Create your views here.

#---------SignUp-----------------------------
class SignUpView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SignUpSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {"success": True, "message": "User registered", "user_id": user.id},
            status=status.HTTP_201_CREATED
        )
    

#---------SignIn-----------------------------   
class SignInView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = SignInSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]

        user = get_object_or_404(User, email=email)

        if not user.check_password(password):
            return Response(
                {"success": False, "message": "Invalid credentials"},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # -------------------------------------------------
        # 🔥 Trigger Celery Task — Sends 3 emails (5-min gap)
        # -------------------------------------------------
        send_repeated_mail.delay(
            user.email,
            user.name,
            1   # first attempt
        )

        # -------------------------------------------------
        # Generate JWT tokens
        # -------------------------------------------------
        refresh = RefreshToken.for_user(user)

        return Response({
            "success": True,
            "access": str(refresh.access_token),
            "refresh": str(refresh),
            "message": "Login successful. Emails will be sent every 5 minutes."
        })

       

#---------Change Password-----------------------------
class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = request.user
        old_password = serializer.validated_data["old_password"]

        if not user.check_password(old_password):
            return Response({"old_password": ["Wrong password"]}, status=400)

        user.set_password(serializer.validated_data["new_password"])
        user.save()

        return Response({"message": "Password changed successfully"}, status=200)

    
#-----------OTP Email Verification-------------------------------
class SendResetOTPView(APIView):
    def post(self, request):
        serializer = SendOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]

        # Check user exists
        if not User.objects.filter(email=email).exists():
            return Response({"success": False, "message": "User not found"}, status=404)

        otp = "123456"  # AUTO OTP (replace with random)
        expires = timezone.now() + timedelta(minutes=5)

        PasswordResetOTP.objects.create(
            email=email,
            otp=otp,
            expires_at=expires
        )

        # Email Send
        send_mail(
            "Your Password Reset OTP",
            f"Your OTP is {otp}. It expires in 5 minutes.",
            None,
            [email],
        )

        return Response({"success": True, "message": "OTP sent to email"})


class VerifyResetOTPView(APIView):
    def post(self, request):
        serializer = VerifyOTPSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        otp = serializer.validated_data["otp"]

        try:
            otp_obj = PasswordResetOTP.objects.filter(email=email, otp=otp).latest("created_at")
        except PasswordResetOTP.DoesNotExist:
            return Response({"success": False, "message": "Invalid OTP"}, status=400)

        if otp_obj.is_expired():
            return Response({"success": False, "message": "OTP expired"}, status=400)

        return Response({"success": True, "message": "OTP verified. You can reset password now."})
    
#---------------Reset Password----------------------------

class ResetPasswordView(APIView):
    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data["email"]
        otp = serializer.validated_data["otp"]
        new_password = serializer.validated_data["new_password"]

        try:
            otp_obj = PasswordResetOTP.objects.filter(email=email, otp=otp).latest("created_at")
        except PasswordResetOTP.DoesNotExist:
            return Response({"success": False, "message": "Invalid OTP"}, status=400)

        if otp_obj.is_expired():
            return Response({"success": False, "message": "OTP expired"}, status=400)

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return Response({"success": False, "message": "User not found"}, status=404)

        user.set_password(new_password)
        user.save()

        return Response({"success": True, "message": "Password reset successful"}, status=200)
    
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        """
        Expect JSON: { "refresh": "<refresh_token>" }
        Also requires Authorization header with access token (IsAuthenticated).
        """
        refresh_token = request.data.get("refresh")

        if not refresh_token:
            return Response({"error": "Refresh token required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            token = RefreshToken(refresh_token)
            # Blacklist the refresh token
            token.blacklist()
            return Response({"message": "Logged out successfully"}, status=status.HTTP_200_OK)
        except Exception as e:
            # Token is invalid / already blacklisted / malformed
            return Response({"error": "Invalid token"}, status=status.HTTP_400_BAD_REQUEST)
        
class LogoutAllView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        tokens = OutstandingToken.objects.filter(user=user)
        for t in tokens:
            try:
                # Avoid duplicating blacklisting (it will raise if already blacklisted)
                BlacklistedToken.objects.get_or_create(token=t)
            except Exception:
                pass
        return Response({"message": "All sessions logged out"}, status=status.HTTP_200_OK)
    



class SendTestEmail(APIView):
    def post(self, request):
        email = request.data.get("email")
        name = request.data.get("name", "User")

        if not email:
            return Response({"error": "Email is required"}, status=400)

        schedule_three_emails(email, name)

        return Response({"status": "Email scheduled"})


