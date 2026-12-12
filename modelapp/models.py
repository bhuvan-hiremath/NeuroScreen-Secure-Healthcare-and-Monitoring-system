from django.db import models
from django.conf import settings


class Assessment(models.Model):
    ASSESSMENT_TYPES = [
        ("parkinsons", "Parkinson's"),
        ("alzheimers", "Alzheimer's"),
    ]
    RISK_LEVELS = [
        ("low", "Low"),
        ("moderate", "Moderate"),
        ("high", "High"),
    ]
    REVIEW_STATUSES = [
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("dismissed", "Dismissed"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="assessments")
    assessment_type = models.CharField(max_length=20, choices=ASSESSMENT_TYPES)

    # Parkinson's (drawing) fields
    image = models.ImageField(upload_to="assessments/drawings/", blank=True, null=True)
    drawing_type = models.CharField(max_length=20, blank=True)
    predicted_class = models.CharField(max_length=100, blank=True)
    confidence = models.FloatField(blank=True, null=True)

    # Alzheimer's (questionnaire) fields
    answers = models.JSONField(blank=True, null=True)
    score = models.IntegerField(blank=True, null=True)

    # Shared result fields
    risk_level = models.CharField(max_length=10, choices=RISK_LEVELS, blank=True)
    recommendation = models.TextField(blank=True)

    # Links the alzheimer's questionnaire result back to the parkinson's
    # drawing result when they were done as one chained screening session.
    linked_to = models.ForeignKey(
        "self", on_delete=models.SET_NULL, blank=True, null=True, related_name="follow_ups"
    )

    # Doctor review fields
    doctor_notes = models.TextField(blank=True)
    reviewed_status = models.CharField(max_length=10, choices=REVIEW_STATUSES, default="pending")
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_assessments",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.get_assessment_type_display()} - {self.user} - {self.created_at:%Y-%m-%d}"