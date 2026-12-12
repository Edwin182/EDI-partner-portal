from django import forms
from .models import ProjectMembership, TestAttempt


class CorrectionAssignmentForm(forms.ModelForm):
    class Meta:
        model = TestAttempt
        fields = ["assigned_to", "correction_note"]
        labels = {
            "assigned_to": "Who should make the correction?",
            "correction_note": "What needs to be fixed?",
        }
        widgets = {
            "correction_note": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, project, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["assigned_to"].queryset = (
            ProjectMembership.objects.filter(project=project)
            .select_related("user")
            .order_by("user__username")
        )
        self.fields["assigned_to"].required = True
        self.fields["correction_note"].required = True