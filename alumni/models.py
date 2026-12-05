from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

MIN_GRADUATION_YEAR = 1808


def current_year():
    return timezone.now().year


# Create your models here.


class BacSeries(models.Model):
    name = models.CharField(max_length=100, unique=True)
    period = models.CharField(
        max_length=100,
        blank=True,
        help_text='E.g. "since 2021", "1995-2020", "before 1995".',
    )
    display_order = models.PositiveIntegerField(
        default=0,
        help_text="Display order (e.g. most recent series first).",
    )

    class Meta:
        verbose_name = "bac series"
        verbose_name_plural = "bac series"
        ordering = ["display_order", "name"]

    def __str__(self):
        return f"{self.name} ({self.period})" if self.period else self.name


class Alumnus(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending review"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"

    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    graduation_year = models.PositiveIntegerField(
        verbose_name="graduation year",
        validators=[
            MinValueValidator(MIN_GRADUATION_YEAR),
            MaxValueValidator(current_year),
        ],
    )
    bac_series = models.ForeignKey(
        BacSeries,
        on_delete=models.PROTECT,
        related_name="alumni",
        null=True,
        blank=True,
        help_text="Temporarily optional: no reference data is seeded yet.",
    )
    current_focus = models.CharField(
        max_length=255,
        blank=True,
        default="",
        help_text=(
            "Short, free-form summary of what they currently study or do, "
            'e.g. "Software engineer at X, focused on distributed systems".'
        ),
    )

    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
        help_text="Only approved alumni are visible on the public site.",
    )

    class Meta:
        verbose_name = "alumnus"
        verbose_name_plural = "alumni"
        ordering = ["-graduation_year", "last_name", "first_name"]

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.graduation_year})"

    @property
    def latest_study_stage(self):
        return self.study_stages.order_by("-start_year", "-order").first()


class StudyStage(models.Model):
    alumnus = models.ForeignKey(
        Alumnus, on_delete=models.CASCADE, related_name="study_stages"
    )
    program = models.CharField(
        max_length=200,
        help_text='E.g. "CPGE MPSI", "Erasmus semester", "Engineering degree".',
    )
    institution = models.CharField(max_length=200, blank=True)
    start_year = models.PositiveSmallIntegerField()
    end_year = models.PositiveSmallIntegerField(
        null=True, blank=True, help_text="Leave empty if still ongoing."
    )
    order = models.PositiveIntegerField(
        default=0, help_text="Manual ordering for stages sharing the same start year."
    )

    class Meta:
        verbose_name = "study stage"
        verbose_name_plural = "study stages"
        ordering = ["order", "start_year"]

    def __str__(self):
        return (
            f"{self.program} ({self.institution})" if self.institution else self.program
        )
