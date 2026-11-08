from django import forms

from .models import Alumnus


class EnrollmentForm(forms.ModelForm):
    class Meta:
        model = Alumnus
        fields = [
            "first_name",
            "last_name",
            "graduation_year",
            "bac_series",
            "current_focus",
        ]
