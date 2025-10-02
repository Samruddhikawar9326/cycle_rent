from django.contrib import admin
from .models import Cycle, CycleImage, CycleCategory, Booking

@admin.register(Cycle)
class CycleAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price_per_hour", "available")
    list_display = ("id", "name", "category", "price_per_hour", "price_per_day", "available")


@admin.register(CycleCategory)
class CycleCategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)

@admin.register(CycleImage)
class CycleImageAdmin(admin.ModelAdmin):
    list_display = ("cycle", "image")

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("user", "cycle", "start_time", "end_time")
    
