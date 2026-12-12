# doctor/admin.py
from django.contrib import admin
from .models import DoctorProfile


@admin.register(DoctorProfile)
class DoctorProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "specialization", "license_number", "created_at")
    list_filter = ("specialization",)
    autocomplete_fields = ["user"]
    search_fields = ("user__username", "user__name", "user__email")