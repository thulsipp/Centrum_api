"""
URL configuration for Centrum project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.urls import path
from .views import (
    SignUpView, SignInView, ChangePasswordView,
    SendResetOTPView, VerifyResetOTPView,
    ResetPasswordView, LogoutView, LogoutAllView,
)

app_name = "user"  

urlpatterns = [
    path("auth/signup/", SignUpView.as_view(), name="signup"),
    path("auth/signin/", SignInView.as_view(), name="signin"),
    path("auth/change-password/", ChangePasswordView.as_view(), name="change-password"),
    path("user/send-otp/", SendResetOTPView.as_view(), name="send-reset-otp"),
    path("user/verify-otp/", VerifyResetOTPView.as_view(), name="verify-otp"),
    path("user/reset-password/", ResetPasswordView.as_view(), name="reset-password"),
    path("user/logout/", LogoutView.as_view(), name="logout"),
    path("user/logout-all/", LogoutAllView.as_view(), name="logout-all"),
    
]


