from django.db import models
from user.models import User
from company.models import Company
from django.utils import timezone

# Create your models here.

class Shop(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    address = models.TextField()
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)

    def __str__(self):
        return self.name



class SiteVisit(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE)

    # Check-in
    time = models.DateTimeField(default=timezone.now)
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)
    address = models.TextField()
    photo = models.ImageField(upload_to="site_visits/", null=True, blank=True)

    # Check-out
    checkout_time = models.DateTimeField(null=True, blank=True)
    checkout_latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    checkout_longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    checkout_address = models.TextField(null=True, blank=True)
    checkout_photo = models.ImageField(upload_to="site_visits/checkout/", null=True, blank=True)

    # Duration (minutes)
    duration_minutes = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.email} → {self.shop.name}"