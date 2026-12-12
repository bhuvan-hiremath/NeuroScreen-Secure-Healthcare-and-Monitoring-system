# patient/views.py
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from modelapp.models import Assessment


@login_required
def dashboard(request):
    assessments = Assessment.objects.filter(user=request.user).order_by("-created_at")
    context = {
        "total_screenings": assessments.count(),
        "latest": assessments.first(),
        "recent_assessments": assessments[:3],
    }
    return render(request, "patient/dashboard.html", context)


@login_required
def assessment_history(request):
    assessments = Assessment.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "patient/assessment_history.html", {"assessments": assessments})