# doctor/urls.py
from django.urls import path
from . import views

app_name = "doctor"

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("patients/", views.patient_list, name="patient_list"),
    path("patients/<int:patient_id>/", views.patient_detail, name="patient_detail"),
    path("review/<int:assessment_id>/", views.review_assessment, name="review_assessment"),
]