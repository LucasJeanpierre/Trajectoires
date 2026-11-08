from django.shortcuts import get_object_or_404, redirect, render

from alumni.forms import EnrollmentForm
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
        if form.is_valid():
            form.save()
            return redirect("alumni:enroll_done")
    else:
        form = EnrollmentForm()
    return render(request, "alumni/enroll.html", {"form": form})


def enroll_done(request):
    return render(request, "alumni/enroll_done.html")
