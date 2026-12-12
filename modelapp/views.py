from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import Http404
from django.urls import reverse

from .models import Assessment


def _parkinsons_recommendation(predicted_class, confidence):
    is_parkinson = "parkinson" in predicted_class.lower()
    if is_parkinson and confidence >= 0.75:
        risk = "high"
        text = (
            "Your drawing pattern shows strong indicators associated with Parkinson's-related "
            "tremor. Please consult a neurologist for a clinical evaluation."
        )
    elif is_parkinson:
        risk = "moderate"
        text = (
            "Your drawing pattern shows some indicators associated with Parkinson's-related "
            "tremor, though confidence is moderate. Consider a follow-up screening or a doctor visit."
        )
    else:
        risk = "low"
        text = (
            "Your drawing pattern does not show significant indicators of Parkinson's-related "
            "tremor. Continue routine monitoring."
        )
    return risk, text


def _alzheimers_recommendation(answers):
    yes_count = sum(
        1 for key in ("question_1", "question_3", "question_4", "question_5")
        if answers.get(key) == "yes"
    )
    try:
        sleep_quality = int(answers.get("question_6", 5))
    except (TypeError, ValueError):
        sleep_quality = 5

    score = yes_count + (1 if sleep_quality <= 3 else 0)

    if score >= 4:
        risk = "high"
        text = (
            "Several responses align with early non-motor warning signs. We recommend "
            "scheduling an evaluation with a neurologist as soon as possible."
        )
    elif score >= 2:
        risk = "moderate"
        text = (
            "A few responses suggest early symptoms worth monitoring. Consider discussing "
            "these with your doctor at your next visit."
        )
    else:
        risk = "low"
        text = "Your responses do not indicate significant early warning signs at this time."
    return risk, score, text


@login_required
def start_assessment(request):
    return render(request, "modelapp/start_assessment.html")


@login_required
def upload_image(request, assessment_type):
    if request.method == "POST":
        image = request.FILES.get("image")
        drawing_type = request.POST.get("drawing_type", "")
        predicted_class = request.POST.get("predicted_class", "")
        confidence_raw = request.POST.get("confidence")
        confidence = float(confidence_raw) if confidence_raw else None

        if not image or not predicted_class:
            messages.error(request, "Please wait for the on-device analysis to finish before submitting.")
            return render(request, "modelapp/upload_image.html")

        risk_level, recommendation = _parkinsons_recommendation(predicted_class, confidence or 0)

        assessment = Assessment.objects.create(
            user=request.user,
            assessment_type=assessment_type,
            image=image,
            drawing_type=drawing_type,
            predicted_class=predicted_class,
            confidence=confidence,
            risk_level=risk_level,
            recommendation=recommendation,
        )

        # Chain straight into the Alzheimer's questionnaire, carrying this
        # assessment's id so both results can be shown together at the end.
        url = reverse("modelapp:questionnaire", args=["alzheimers"]) + f"?prev={assessment.id}"
        return redirect(url)

    return render(request, "modelapp/upload_image.html")


@login_required
def questionnaire(request, assessment_type):
    prev_id = request.GET.get("prev") or request.POST.get("prev")

    if request.method == "POST":
        answers = {
            "question_1": request.POST.get("question_1"),
            "question_2": request.POST.get("question_2"),
            "question_3": request.POST.get("question_3"),
            "question_4": request.POST.get("question_4"),
            "question_5": request.POST.get("question_5"),
            "question_6": request.POST.get("question_6"),
            "question_7": request.POST.get("question_7", ""),
        }
        risk_level, score, recommendation = _alzheimers_recommendation(answers)

        linked = None
        if prev_id:
            linked = Assessment.objects.filter(id=prev_id, user=request.user).first()

        assessment = Assessment.objects.create(
            user=request.user,
            assessment_type=assessment_type,
            answers=answers,
            score=score,
            risk_level=risk_level,
            recommendation=recommendation,
            linked_to=linked,
        )
        return redirect("modelapp:result", assessment_id=assessment.id)

    return render(request, "modelapp/questionnaire.html", {"prev_id": prev_id})


def _can_view_assessment(user, assessment):
    if assessment.user_id == user.id:
        return True
    # Imported locally to avoid a circular import with caretaker/views.py,
    # which already imports modelapp.models at module level.
    from caretaker.models import CaretakerAssignment
    return CaretakerAssignment.objects.filter(
        caretaker=user, patient_id=assessment.user_id, is_active=True
    ).exists()


@login_required
def result(request, assessment_id):
    assessment = get_object_or_404(Assessment, id=assessment_id)
    if not _can_view_assessment(request.user, assessment):
        raise Http404("No Assessment matches the given query.")
    return render(request, "modelapp/result.html", {
        "assessment": assessment,
        "linked": assessment.linked_to,
    })

# overall analytics dashboard


# --- add these imports near the top of modelapp/views.py ---
from datetime import date
from django.db.models import Count, Avg
from django.db.models.functions import TruncMonth
from django.contrib.auth import get_user_model
from django.utils import timezone
UserModel = get_user_model()


def _patient_queryset():
    """Plain users: not staff/superuser, and not a doctor or caretaker."""
    return UserModel.objects.filter(
        is_staff=False,
        is_superuser=False,
        doctor_profile__isnull=True,
        caretaker_profile__isnull=True,
    )


def _last_n_months(n=6):
    today = timezone.localdate().replace(day=1)
    year, month = today.year, today.month
    months = []
    for _ in range(n):
        months.append(date(year, month, 1))
        month -= 1
        if month == 0:
            month, year = 12, year - 1
    return list(reversed(months))


def _analytics_context():
    assessments = Assessment.objects.all()

    risk_map = {
        row["risk_level"]: row["count"]
        for row in assessments.values("risk_level").annotate(count=Count("id"))
    }
    risk_values = [risk_map.get("low", 0), risk_map.get("moderate", 0), risk_map.get("high", 0)]

    type_map = {
        row["assessment_type"]: row["count"]
        for row in assessments.values("assessment_type").annotate(count=Count("id"))
    }
    type_values = [type_map.get("parkinsons", 0), type_map.get("alzheimers", 0)]

    months = _last_n_months(6)
    monthly_map = {
        row["month"].date(): row["count"]
        for row in (
            assessments
            .annotate(month=TruncMonth("created_at"))
            .values("month")
            .annotate(count=Count("id"))
        )
        if row["month"] is not None
    }
    trend_labels = [m.strftime("%b") for m in months]
    trend_values = [monthly_map.get(m, 0) for m in months]

    avg_confidence = assessments.exclude(confidence__isnull=True).aggregate(avg=Avg("confidence"))["avg"]
    average_confidence = round(avg_confidence * 100, 1) if avg_confidence else 0

    doctors = UserModel.objects.filter(doctor_profile__isnull=False)
    caretakers = UserModel.objects.filter(caretaker_profile__isnull=False)
    patients = _patient_queryset()

    def _display_names(queryset):
        return [u.get_full_name() or u.username for u in queryset]

    return {
        "total_assessments": assessments.count(),
        "high_risk_count": risk_map.get("high", 0),
        "average_confidence": average_confidence,
        "risk_values": risk_values,
        "type_values": type_values,
        "trend_labels": trend_labels,
        "trend_values": trend_values,
        "total_doctors": doctors.count(),
        "total_caretakers": caretakers.count(),
        "total_patients": patients.count(),
        "doctor_names": _display_names(doctors),
        "caretaker_names": _display_names(caretakers),
        "patient_names": _display_names(patients),
    }

@login_required
def dashboard(request):
    return render(request, "modelapp/dashboard_analytics.html", _analytics_context())

import requests
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

THINGSPEAK_CHANNEL_ID = "3500741"
THINGSPEAK_READ_API_KEY = "QWCFJ1KQM3MP1MNE"
THINGSPEAK_URL = f"https://api.thingspeak.com/channels/{THINGSPEAK_CHANNEL_ID}/feeds.json"


@login_required
def live_dashboard(request):
    context = {
        "latest_temp": None,
        "latest_bpm": None,
        "latest_time": None,
        "labels": [],
        "temps": [],
        "bpms": [],
        "error": None,
    }

    try:
        response = requests.get(
            THINGSPEAK_URL,
            params={"api_key": THINGSPEAK_READ_API_KEY, "results": 20},
            timeout=5,
        )
        response.raise_for_status()
        data = response.json()
        feeds = data.get("feeds", [])

        for entry in feeds:
            temp = entry.get("field1")
            bpm = entry.get("field2")
            created_at = entry.get("created_at")

            if temp is not None:
                context["temps"].append(float(temp))
            if bpm is not None:
                context["bpms"].append(float(bpm))
            if created_at:
                context["labels"].append(created_at[11:19])  # HH:MM:SS

        if feeds:
            last = feeds[-1]
            context["latest_temp"] = last.get("field1")
            context["latest_bpm"] = last.get("field2")
            context["latest_time"] = last.get("created_at")

    except (requests.RequestException, ValueError) as e:
        context["error"] = str(e)

    return render(request, "dashboard/dashboard.html", context)