from django.contrib.auth.decorators import login_required
from .models import ProjectMembership, Milestone, TestAttempt
from django.conf import settings
from django.shortcuts import get_object_or_404, render, redirect
from .forms import CorrectionAssignmentForm
from projects.models import Project

from read_850 import check_850


def home(request):
    return render(request, "portal/home.html")

def edi(request):
    return render(request, "portal/edi.html")


def development(request):
    projects = Project.objects.order_by("pk")
    return render(request, "portal/development.html", {"projects": projects})


def workbench(request):
    order_text = ""
    findings = []

    if request.method == "POST":
        if request.POST.get("action") == "load_sample":
            sample_path = settings.BASE_DIR / "samples" / "850_control_mismatch.edi"
            order_text = sample_path.read_text(encoding="utf-8")
        else:
            order_text = request.POST.get("order_text", "")
            findings, _ = check_850(order_text)

    return render(request, "portal/workbench.html", {
        "order_text": order_text,
        "findings": findings,
    })

@login_required(login_url="login")
def my_projects(request):
    memberships = (
        ProjectMembership.objects
        .filter(user=request.user)
        .select_related("project__partner")
        .order_by("project__partner__name", "project__name")
    )

    return render(request, "portal/my_projects.html", {
        "memberships": memberships,
    })

@login_required(login_url="login")
def project_detail(request, project_id):
    membership = get_object_or_404(
        ProjectMembership.objects.select_related("project__partner"),
        user=request.user,
        project_id=project_id,
    )

    return render(request, "portal/project_detail.html", {
        "project": membership.project,
        "milestones": membership.project.milestones.order_by("pk"),
    })

@login_required(login_url="login")
def milestone_workbench(request, project_id, milestone_id):
    membership = get_object_or_404(
        ProjectMembership.objects.select_related("project__partner"),
        user=request.user,
        project_id=project_id,
    )
    milestone = get_object_or_404(
        Milestone,
        pk=milestone_id,
        project=membership.project,
    )

    attempts = milestone.attempts.order_by("-submitted_at", "-pk")
    order_text = ""

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "load_sample":
            sample_path = settings.BASE_DIR / "samples" / "850_control_mismatch.edi"
            order_text = sample_path.read_text(encoding="utf-8")

        elif action == "run_checks":
            order_text = request.POST.get("order_text", "")
            findings, finished_checks = check_850(order_text)
            passed = finished_checks and not any(
                message.startswith("FAIL:") for message in findings
            )

            TestAttempt.objects.create(
                milestone=milestone,
                order_text=order_text,
                findings=findings,
                passed=passed,
            )

            return redirect(
                "milestone_workbench",
                project_id=project_id,
                milestone_id=milestone.pk,
            )
    else:
        latest_attempt = attempts.first()
        if latest_attempt:
            order_text = latest_attempt.order_text

    return render(request, "portal/milestone_workbench.html", {
        "project": membership.project,
        "milestone": milestone,
        "order_text": order_text,
        "attempts": attempts,
        "membership": membership,
    })

@login_required(login_url="login")
def assign_correction(request, project_id, milestone_id, attempt_id):
    membership = get_object_or_404(
        ProjectMembership,
        project_id=project_id,
        user=request.user,
        role="consultant",
    )

    attempt = get_object_or_404(
        TestAttempt,
        pk=attempt_id,
        milestone_id=milestone_id,
        milestone__project_id=membership.project_id,
        passed=False,
    )

    if request.method == "POST":
        form = CorrectionAssignmentForm(
            request.POST,
            project=membership.project,
            instance=attempt,
        )
        if form.is_valid():
            form.save()
            return redirect(
                "milestone_workbench",
                project_id=project_id,
                milestone_id=milestone_id,
            )
    else:
        form = CorrectionAssignmentForm(
            project=membership.project,
            instance=attempt,
        )

    return render(request, "portal/assign_correction.html", {
        "form": form,
        "attempt": attempt,
    })