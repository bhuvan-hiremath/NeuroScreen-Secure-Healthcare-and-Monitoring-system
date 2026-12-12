# doctor/models.py
from django.db import models
from django.conf import settings


class DoctorProfile(models.Model):
    SPECIALIZATION_CHOICES = [
        ("neurology", "Neurology"),
    ("geriatrics", "Geriatrics"),
    ("psychiatry", "Psychiatry"),
    ("general_medicine", "General Medicine"),
    ("neurosurgery", "Neurosurgery"),
    ("internal_medicine", "Internal Medicine"),

    ("cardiology", "Cardiology"),
    ("pulmonology", "Pulmonology"),
    ("nephrology", "Nephrology"),
    ("gastroenterology", "Gastroenterology"),
    ("endocrinology", "Endocrinology"),
    ("rheumatology", "Rheumatology"),
    ("oncology", "Oncology"),
    ("hematology", "Hematology"),
    ("infectious_disease", "Infectious Disease"),

    ("orthopedics", "Orthopedics"),
    ("pediatrics", "Pediatrics"),
    ("dermatology", "Dermatology"),
    ("ophthalmology", "Ophthalmology"),
    ("ent", "ENT (Otolaryngology)"),
    ("gynecology", "Gynecology"),
    ("obstetrics", "Obstetrics"),
    ("urology", "Urology"),

    ("physical_medicine", "Physical Medicine & Rehabilitation"),
    ("pain_medicine", "Pain Medicine"),
    ("emergency_medicine", "Emergency Medicine"),
    ("family_medicine", "Family Medicine"),
    ("preventive_medicine", "Preventive Medicine"),
    ("radiology", "Radiology"),
    ("pathology", "Pathology"),
    ("anesthesiology", "Anesthesiology"),

    ("clinical_psychology", "Clinical Psychology"),
    ("neuropsychology", "Neuropsychology"),
    ("other", "Other"),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="doctor_profile",
    )
    specialization = models.CharField(
        max_length=30,
        choices=SPECIALIZATION_CHOICES,
        blank=True,
    )
    license_number = models.CharField(max_length=50, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Dr. {self.user.name}"