# doctor/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.utils import timezone

from modelapp.models import Assessment

UserModel = get_user_model()

# Restricts a view to users who actually have a DoctorProfile, not just any
# logged-in account. Without this, any authenticated patient or caretaker
# could browse every patient's record through these URLs.
doctor_required = user_passes_test(lambda u: u.is_authenticated and hasattr(u, "doctor_profile"))


def patient_queryset():
    return UserModel.objects.filter(
        is_staff=False,
        is_superuser=False,
        doctor_profile__isnull=True,
        caretaker_profile__isnull=True,
    )


@login_required
@doctor_required
def dashboard(request):
    patients = patient_queryset()
    all_assessments = Assessment.objects.filter(user__in=patients)
    pending = all_assessments.filter(reviewed_status="pending").order_by("-created_at")

    context = {
        "total_patients": patients.count(),
        "pending_review_count": pending.count(),
        "high_risk_count": all_assessments.filter(risk_level="high").count(),
        "notes_today": all_assessments.filter(
            reviewed_at__date=timezone.localdate()
        ).exclude(doctor_notes="").count(),
        "pending_assessments": pending.select_related("user")[:5],
    }
    return render(request, "doctor/dashboard.html", context)


@login_required
@doctor_required
def patient_list(request):
    patients = patient_queryset()
    q = request.GET.get("q")
    if q:
        patients = patients.filter(name__icontains=q) | patients.filter(email__icontains=q)

    patient_rows = []
    for patient in patients:
        assessments = Assessment.objects.filter(user=patient)
        latest = assessments.order_by("-created_at").first()
        patient_rows.append({
            "patient": patient,
            "total": assessments.count(),
            "latest_risk": latest.risk_level if latest else None,
        })

    return render(request, "doctor/patient_list.html", {"patient_rows": patient_rows, "query": q or ""})


@login_required
@doctor_required
def patient_detail(request, patient_id):
    patient = get_object_or_404(patient_queryset(), pk=patient_id)
    assessments = Assessment.objects.filter(user=patient).order_by("-created_at")
    latest = assessments.first()

    context = {
        "patient": patient,
        "assessments": assessments,
        "total_assessments": assessments.count(),
        "latest_risk_level": latest.risk_level if latest else None,
    }
    return render(request, "doctor/patient_detail.html", context)


@login_required
@doctor_required
def review_assessment(request, assessment_id):
    assessment = get_object_or_404(Assessment, id=assessment_id, user__in=patient_queryset())

    if request.method == "POST":
        assessment.doctor_notes = request.POST.get("doctor_notes", "")
        assessment.reviewed_status = request.POST.get("reviewed_status", "pending")
        assessment.reviewed_by = request.user
        assessment.reviewed_at = timezone.now()
        assessment.save(update_fields=["doctor_notes", "reviewed_status", "reviewed_by", "reviewed_at"])
        messages.success(request, "Review saved.")
        return redirect("doctor:patient_detail", patient_id=assessment.user_id)

    return render(request, "doctor/review_assessment.html", {"assessment": assessment})