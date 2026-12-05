# Create your tests here.
import datetime
from unittest import mock

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .forms import EnrollmentForm
from .models import MIN_GRADUATION_YEAR, Alumnus, BacSeries, StudyStage


class AlumniPagesTests(TestCase):
    def setUp(self):
        self.alumnus = Alumnus.objects.create(
            email="john.doe@example.com",
            first_name="John",
            last_name="Doe",
            graduation_year=2020,
            status=Alumnus.Status.APPROVED,
        )
        self.stages = [
            StudyStage.objects.create(
                alumnus=self.alumnus,
                program="Preparatory class",
                institution="Central High School",
                start_year=2020,
                end_year=2022,
            ),
            StudyStage.objects.create(
                alumnus=self.alumnus,
                program="Engineering degree",
                institution="Technical University",
                start_year=2022,
            ),
        ]

    def test_alumni_list_displays_alumnus(self):
        response = self.client.get(reverse("alumni:list"))

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, self.alumnus.email)
        self.assertContains(response, self.alumnus.first_name)
        self.assertContains(response, self.alumnus.last_name)
        self.assertContains(response, str(self.alumnus.graduation_year))
        self.assertContains(
            response,
            reverse("alumni:detail", kwargs={"pk": self.alumnus.pk}),
        )

    def test_alumnus_detail_displays_all_study_stages(self):
        response = self.client.get(
            reverse("alumni:detail", kwargs={"pk": self.alumnus.pk})
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, self.alumnus.email)
        self.assertContains(response, self.alumnus.first_name)
        self.assertContains(response, self.alumnus.last_name)
        for stage in self.stages:
            self.assertContains(response, stage.program)
            self.assertContains(response, stage.institution)
            self.assertContains(
                response, f"{stage.start_year} - {stage.end_year or 'ongoing'}"
            )


def valid_data(**overrides):
    data = {
        "email": "alice.bob@example.com",
        "first_name": "Alice",
        "last_name": "Bob",
        "graduation_year": 2018,
        "current_focus": "Software engineer",
    }
    data.update(overrides)
    return data


class EnrollmentFormTests(TestCase):
    def test_valid_data_is_accepted(self):
        self.assertTrue(EnrollmentForm(valid_data()).is_valid())

    def test_status_is_not_a_form_field(self):
        self.assertNotIn("status", EnrollmentForm().fields)

    def test_status_sent_by_the_client_is_ignored(self):
        form = EnrollmentForm(valid_data(status="approved"))
        alumnus = form.save()
        self.assertEqual(alumnus.status, Alumnus.Status.PENDING)

    def test_required_fields(self):
        for name in ("first_name", "last_name", "graduation_year"):
            with self.subTest(field=name):
                form = EnrollmentForm(valid_data(**{name: ""}))
                self.assertFalse(form.is_valid())
                self.assertIn(name, form.errors)

    def test_current_focus_is_optional(self):
        self.assertTrue(EnrollmentForm(valid_data(current_focus="")).is_valid())

    def test_max_lengths(self):
        for name in ("first_name", "last_name", "current_focus"):
            max_length = Alumnus._meta.get_field(name).max_length
            with self.subTest(field=name):
                self.assertTrue(
                    EnrollmentForm(valid_data(**{name: "a" * max_length})).is_valid()
                )
                form = EnrollmentForm(valid_data(**{name: "a" * (max_length + 1)}))
                self.assertFalse(form.is_valid())
                self.assertIn(name, form.errors)

    def test_graduation_year_out_of_range_is_rejected(self):
        for year in (MIN_GRADUATION_YEAR - 1, timezone.now().year + 1):
            with self.subTest(year=year):
                form = EnrollmentForm(valid_data(graduation_year=year))
                self.assertFalse(form.is_valid())
                self.assertIn("graduation_year", form.errors)

    def test_year_is_accepted_when_the_clock_reaches_it(self):
        future_year = timezone.now().year + 5
        fake_now = datetime.datetime(future_year, 1, 1, tzinfo=datetime.UTC)
        with mock.patch("alumni.models.timezone.now", return_value=fake_now):
            self.assertTrue(
                EnrollmentForm(valid_data(graduation_year=future_year)).is_valid()
            )

    def test_unknown_bac_series_is_rejected(self):
        form = EnrollmentForm(valid_data(bac_series=9999))
        self.assertFalse(form.is_valid())
        self.assertIn("bac_series", form.errors)

    def test_existing_bac_series_is_accepted(self):
        series = BacSeries.objects.create(name="S")
        self.assertTrue(EnrollmentForm(valid_data(bac_series=series.pk)).is_valid())

    def test_bac_series_is_optional(self):
        self.assertTrue(EnrollmentForm(valid_data(bac_series="")).is_valid())
