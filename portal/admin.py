from django.contrib import admin
from .models import Milestone, OnboardingProject, TradingPartner, TestAttempt, ProjectMembership

# Register your models here.

admin.site.register(TradingPartner)
admin.site.register(OnboardingProject)
admin.site.register(Milestone)
admin.site.register(TestAttempt)
admin.site.register(ProjectMembership)