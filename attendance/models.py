from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


class Attendance(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)

    check_in = models.DateTimeField(null=True, blank=True)
    check_in_lat = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    check_in_long = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    check_in_address = models.TextField(null=True, blank=True)

    check_out = models.DateTimeField(null=True, blank=True)
    check_out_lat = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    check_out_long = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    check_out_address = models.TextField(null=True, blank=True)
    check_in_photo = models.ImageField(upload_to="attendance/", null=True, blank=True)
    check_out_photo = models.ImageField(upload_to="attendance/", null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} - {self.check_in}"
