from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.thesis.models import Thesis

class Command(BaseCommand):
    help = "Archive theses older than N years (default: 5 years)."

    def add_arguments(self, parser):
        parser.add_argument('--years', type=int, default=5, help="Number of years before a thesis is archived")
        parser.add_argument('--dry-run', action='store_true', help="Show which theses would be archived without updating")

    def handle(self, *args, **options):
        years = options['years']
        dry_run = options['dry_run']

        cutoff = timezone.now() - timedelta(days=365 * years)

        theses = Thesis.objects.filter(
            is_archived=False,
            date_created__lte=cutoff,
            status="approved"   # ✅ archive only approved
        )

        if dry_run:
            self.stdout.write(f"[DRY RUN] Found {theses.count()} theses older than {years} years")
            for t in theses:
                self.stdout.write(f"- {t.title} ({t.date_created.date()})")
        else:
            updated = theses.update(is_archived=True, archived_at=timezone.now())
            self.stdout.write(self.style.SUCCESS(f"Archived {updated} theses older than {years} years."))
