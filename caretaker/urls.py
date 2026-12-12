# caretaker/urls.py
from django.urls import path
from . import views

app_name = "caretaker"

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("patients/", views.patient_list, name="patient_list"),
    path("patients/<int:patient_id>/", views.patient_detail, name="patient_detail"),
    path("assign/", views.assign_caretaker, name="assign_caretaker"),
]