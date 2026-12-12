# caretaker/admin.py
from django.contrib import admin
from .models import CaretakerProfile, CaretakerAssignment


@admin.register(CaretakerProfile)
class CaretakerProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "created_at")
    autocomplete_fields = ["user"]
    search_fields = ("user__username", "user__name", "user__email")


@admin.register(CaretakerAssignment)
class CaretakerAssignmentAdmin(admin.ModelAdmin):
    list_display = ("caretaker", "patient", "assigned_by", "assigned_at", "is_active")
    list_filter = ("is_active",)
    autocomplete_fields = ["caretaker", "patient", "assigned_by"]
    search_fields = ("caretaker__username", "patient__username")