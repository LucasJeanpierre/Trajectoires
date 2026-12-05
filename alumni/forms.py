from django import forms
from django.forms import inlineformset_factory

from .models import Alumnus, StudyStage


class EnrollmentForm(forms.ModelForm):
    class Meta:
        model = Alumnus
        fields = [
            "email",
            "first_name",
            "last_name",
            "graduation_year",
            "bac_series",
            "current_focus",
        ]


StudyStageFormSet = inlineformset_factory(
    Alumnus,
    StudyStage,
    fields=[
        "program",
        "institution",
        "start_year",
        "end_year",
    ],
    extra=1,
    can_delete=True,
    max_num=20,
    validate_max=True,
    absolute_max=20,
)
