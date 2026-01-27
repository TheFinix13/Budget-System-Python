from django.core.management.base import BaseCommand
from organizations.models import Organization


class Command(BaseCommand):
    help = 'List all organizations in the database'

    def handle(self, *args, **options):
        qs = Organization.objects.all().select_related('organization_type').order_by('created_at')
        if not qs.exists():
            self.stdout.write(self.style.WARNING('No organizations found.'))
            return
        for o in qs:
            self.stdout.write(
                f'  id={o.id} | name={o.name!r} | email={o.email} | '
                f'type={o.organization_type.code} | created={o.created_at}'
            )
        self.stdout.write(self.style.SUCCESS(f'\nTotal: {qs.count()} organization(s)'))
