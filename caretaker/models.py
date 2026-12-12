# caretaker/models.py
from django.db import models
from django.conf import settings


class CaretakerProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="caretaker_profile",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Caretaker: {self.user.name}"


class CaretakerAssignment(models.Model):
    caretaker = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="assigned_patients",
    )
    patient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="assigned_caretakers",
    )
    assigned_at = models.DateTimeField(auto_now_add=True)
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assignments_made",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("caretaker", "patient")
        ordering = ["-assigned_at"]

    def __str__(self):
        return f"{self.caretaker} -> {self.patient}"