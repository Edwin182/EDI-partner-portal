from django.conf import settings
from django.db import models


class TradingPartner(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name


class OnboardingProject(models.Model):
    name = models.CharField(max_length=200)
    partner = models.ForeignKey(
        TradingPartner,
        on_delete=models.PROTECT,
        related_name="projects",
    )

    def __str__(self):
        return f"{self.partner.name} — {self.name}"


class Milestone(models.Model):
    project = models.ForeignKey(
        OnboardingProject,
        on_delete=models.PROTECT,
        related_name="milestones",
    )
    name = models.CharField(max_length=200)

    def __str__(self):
        return f"{self.project} — {self.name}"

class TestAttempt(models.Model):
    milestone = models.ForeignKey(
        Milestone,
        on_delete=models.PROTECT,
        related_name="attempts",
    )
    order_text = models.TextField()
    findings = models.JSONField(default=list)
    passed = models.BooleanField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        result = "Passed" if self.passed else "Failed"
        return f"{self.milestone} — {result}"

class ProjectMembership(models.Model):
    project = models.ForeignKey(
        OnboardingProject,
        on_delete=models.CASCADE,
        related_name="memberships",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="project_memberships",
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["project", "user"],
                name="unique_project_membership",
            )
        ]

    def __str__(self):
        return f"{self.user} — {self.project}"