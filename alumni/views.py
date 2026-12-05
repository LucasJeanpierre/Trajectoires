from django.core.mail import send_mail
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string

from alumni.forms import EnrollmentForm, StudyStageFormSet
from alumni.models import Alumnus

# Create your views here.


def home(request):
    return render(request, "alumni/home.html")


def alumni_list(request):
    alumni = Alumnus.objects.filter(status=Alumnus.Status.APPROVED)
    return render(request, "alumni/alumni_list.html", {"alumni": alumni})


def alumnus_detail(request, pk):
    alumnus = get_object_or_404(
        Alumnus.objects.filter(status=Alumnus.Status.APPROVED).prefetch_related(
            "study_stages"
        ),
        pk=pk,
    )
    return render(request, "alumni/alumnus_detail.html", {"alumnus": alumnus})


def enroll(request):
    if request.method == "POST":
        form = EnrollmentForm(request.POST)
        formset = StudyStageFormSet(
            request.POST,
            instance=form.instance,
            prefix="study_stages",
        )
        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                alumnus = form.save()
                formset.instance = alumnus
                formset.save()

                transaction.on_commit(
                    lambda: send_mail(
                        subject="Thank you for joining Trajectoires",
                        message=(
                            f"Hello {alumnus.first_name},\n\n"
                            "Thank you for joining the Trajectoires alumni directory. "
                        ),
                        from_email=None,
                        recipient_list=[alumnus.email],
                    )
                )

            return redirect("alumni:enroll_done")
    else:
        form = EnrollmentForm()
        formset = StudyStageFormSet(
            instance=form.instance,
            prefix="study_stages",
        )
    return render(
        request,
        "alumni/enroll.html",
        {
            "form": form,
            "formset": formset,
        },
    )


def add_study_stage(request):
    formset = StudyStageFormSet(
        instance=Alumnus(),
        prefix="study_stages",
    )

    html = render_to_string(
        "alumni/components/study_stage.html",
        {"stage_form": formset.empty_form},
        request=request,
    )

    return HttpResponse(html)


def enroll_done(request):
    return render(request, "alumni/enroll_done.html")
