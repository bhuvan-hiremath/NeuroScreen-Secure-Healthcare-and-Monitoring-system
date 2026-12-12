# modelapp/admin.py
from django.contrib import admin
from .models import Assessment


@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "assessment_type",
        "risk_level",
        "confidence",
        "score",
        "created_at",
    )
    list_filter = ("assessment_type", "risk_level", "created_at")
    search_fields = ("user__username", "user__name", "user__email", "predicted_class")
    autocomplete_fields = ["user", "linked_to"]
    readonly_fields = ("created_at",)
    date_hierarchy = "created_at"
    ordering = ("-created_at",)

    fieldsets = (
        (None, {
            "fields": ("user", "assessment_type", "linked_to", "created_at")
        }),
        ("Parkinson's (Drawing)", {
            "fields": ("image", "drawing_type", "predicted_class", "confidence"),
            "classes": ("collapse",),
        }),
        ("Alzheimer's (Questionnaire)", {
            "fields": ("answers", "score"),
            "classes": ("collapse",),
        }),
        ("Result", {
            "fields": ("risk_level", "recommendation"),
        }),
    )