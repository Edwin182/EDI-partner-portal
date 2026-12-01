from django.core.management.base import BaseCommand
from django.db import transaction

from portal.models import Milestone, OnboardingProject, TradingPartner


class Command(BaseCommand):
    help = "Set up Summit Supply's demo project and EDI 850 milestone."

    @transaction.atomic
    def handle(self, *args, **options):
        partner, partner_created = TradingPartner.objects.get_or_create(
            name="Summit Supply",
        )
        project, project_created = OnboardingProject.objects.get_or_create(
            partner=partner,
            name="Purchase Order Onboarding",
        )
        milestone, milestone_created = Milestone.objects.get_or_create(
            project=project,
            name="EDI 850 Purchase Order Test",
        )

        created_count = sum([partner_created, project_created, milestone_created])
        self.stdout.write(f"Demo ready: {milestone}")
        self.stdout.write(f"New records created: {created_count}")