# modelapp/urls.py
from django.urls import path
from . import views

app_name = "modelapp"

urlpatterns = [
    path("start/", views.start_assessment, name="start_assessment"),
    path("upload/<str:assessment_type>/", views.upload_image, name="upload_image"),
    path("questionnaire/<str:assessment_type>/", views.questionnaire, name="questionnaire"),
    path("result/<int:assessment_id>/", views.result, name="result"),
    path("live/", views.live_dashboard, name="live_dashboard"),
    path("dashboard/", views.dashboard, name="dashboard"),
    
    
]