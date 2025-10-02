from django.db import models
from django.contrib.auth.models import User
from django.conf import settings
from django.utils import timezone



class CycleCategory(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Cycle(models.Model):
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, default="General")  # safe default
    description = models.TextField(default="No description available")  # avoid NULL error
    price_per_day = models.DecimalField(max_digits=8, decimal_places=2, default=0)  # safe default
    price_per_hour = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)  
    image = models.ImageField(upload_to="cycles/", blank=True, null=True)  # optional
    available = models.BooleanField(default=True)  # ✅ added availability field
    location_name = models.CharField(max_length=100, default="Unknown")  # default to avoid migration issues# e.g. "Bandra"
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
   
    
    def __str__(self):
        return self.name


class CycleImage(models.Model):
    cycle = models.ForeignKey(Cycle, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="cycles/")

    def __str__(self):
        return f"Image for {self.cycle.name}"


class Booking(models.Model):
    STATUS_CHOICES = [
        ('PENDING','Pending'),
        ('CONFIRMED','Confirmed'),
        ('CANCELLED','Cancelled'),
        ('COMPLETED','Completed'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    cycle = models.ForeignKey(Cycle, on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    booked_at = models.DateTimeField(auto_now_add=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True) 

    payment_id = models.CharField(max_length=100, blank=True, null=True)   # Razorpay/Stripe ID
    payment_status = models.CharField(max_length=20, default="INITIATED")  # INITIATED/PAID/FAILED
   
    
    def __str__(self):
        return f"{self.user.username} - {self.cycle.name}"
