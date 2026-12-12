from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages

from .models import CaretakerAssignment
from .forms import AssignCaretakerForm
from modelapp.models import Assessment


@login_required
def dashboard(request):
    assignments = CaretakerAssignment.objects.filter(
        caretaker=request.user, is_active=True
    ).select_related("patient")

    patients = [a.patient for a in assignments]
    high_risk_patients = 0
    patient_activity = []

    for patient in patients:
        patient_assessments = Assessment.objects.filter(user=patient)
        latest = patient_assessments.order_by("-created_at").first()
        if latest and latest.risk_level == "high":
            high_risk_patients += 1
        if latest:
            patient_activity.append({"patient": patient, "assessment": latest})

    patient_activity.sort(key=lambda row: row["assessment"].created_at, reverse=True)

    context = {
        "total_patients": assignments.count(),
        "high_risk_patients": high_risk_patients,
        "pending_reviews": 0,  # no defined source yet
        "patient_activity": patient_activity[:5],
    }
    return render(request, "caretaker/dashboard.html", context)


@login_required
def patient_list(request):
    assignments = CaretakerAssignment.objects.filter(
        caretaker=request.user, is_active=True
    ).select_related("patient")
    patients = [a.patient for a in assignments]
    return render(request, "caretaker/patient_list.html", {"patients": patients})


@login_required
def patient_detail(request, patient_id):
    assignment = get_object_or_404(
        CaretakerAssignment, caretaker=request.user, patient_id=patient_id, is_active=True
    )
    patient = assignment.patient
    assessments = Assessment.objects.filter(user=patient).order_by("-created_at")
    context = {"patient": patient, "assessments": assessments}
    return render(request, "caretaker/patient_detail.html", context)


@user_passes_test(lambda u: u.is_staff)
def assign_caretaker(request):
    if request.method == "POST":
        form = AssignCaretakerForm(request.POST)
        if form.is_valid():
            assignment, created = CaretakerAssignment.objects.get_or_create(
                caretaker=form.cleaned_data["caretaker"],
                patient=form.cleaned_data["patient"],
                defaults={"assigned_by": request.user},
            )
            if not created:
                assignment.is_active = True
                assignment.save(update_fields=["is_active"])
            messages.success(request, "Caretaker assigned successfully.")
            return redirect("caretaker:assign_caretaker")
    else:
        form = AssignCaretakerForm()
    return render(request, "caretaker/assign_caretaker.html", {"form": form})