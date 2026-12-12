from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()


class AssignCaretakerForm(forms.Form):
    caretaker = forms.ModelChoiceField(
        queryset=User.objects.filter(caretaker_profile__isnull=False),
        label="Caretaker",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    patient = forms.ModelChoiceField(
        # Assumes patients are plain users with neither a caretaker_profile
        # nor staff status. Tell me if patients have their own profile model
        # and I'll filter on that instead.
        queryset=User.objects.filter(caretaker_profile__isnull=True, is_staff=False),
        label="Patient",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    def clean(self):
        cleaned_data = super().clean()
        caretaker = cleaned_data.get("caretaker")
        patient = cleaned_data.get("patient")
        if caretaker and patient and caretaker == patient:
            raise forms.ValidationError("Caretaker and patient can't be the same user.")
        return cleaned_data