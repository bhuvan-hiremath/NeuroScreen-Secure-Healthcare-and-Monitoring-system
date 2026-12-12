# patient/urls.py
from django.urls import path
from . import views

app_name = "patient"

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("history/", views.assessment_history, name="assessment_history"),
]