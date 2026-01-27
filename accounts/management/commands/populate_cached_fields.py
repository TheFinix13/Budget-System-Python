"""
Management command to populate cached username/email fields for existing records.

Usage:
    python manage.py populate_cached_fields
"""

from django.core.management.base import BaseCommand
from accounts.models import OrganizationMembership, UserProfile
from organizations.models import Organization
from departments.models import Department


class Command(BaseCommand):
    help = 'Populate cached username/email fields for existing records'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Run without making changes (dry run)',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']

        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN MODE - No changes will be made\n'))

        # Populate UserProfiles records
        self.stdout.write('Populating UserProfiles cached fields...')
        memberships = UserProfile.objects.all()
        count = 0
        for membership in memberships:
            if not dry_run:
                membership.save()  # Triggers auto-population
            count += 1
        self.stdout.write(
            self.style.SUCCESS(f'✓ Processed {count} user profiles\n')
        )

        # Populate OrganizationMembership records
        self.stdout.write('Populating OrganizationMembership cached fields...')
        memberships = OrganizationMembership.objects.all()
        count = 0
        for membership in memberships:
            if not dry_run:
                membership.save()  # Triggers auto-population
            count += 1
        self.stdout.write(
            self.style.SUCCESS(f'✓ Processed {count} organization memberships\n')
        )

        # Populate Organization records
        self.stdout.write('Populating Organization cached fields...')
        organizations = Organization.objects.all()
        count = 0
        for org in organizations:
            if not dry_run:
                org.save()  # Triggers auto-population
            count += 1
        self.stdout.write(
            self.style.SUCCESS(f'✓ Processed {count} organizations\n')
        )

        # Populate Department records
        self.stdout.write('Populating Department cached fields...')
        departments = Department.objects.all()
        count = 0
        for dept in departments:
            if not dry_run:
                dept.save()  # Triggers auto-population
            count += 1
        self.stdout.write(
            self.style.SUCCESS(f'✓ Processed {count} departments\n')
        )

        if dry_run:
            self.stdout.write(self.style.WARNING('\nDRY RUN - No changes were made'))
        else:
            self.stdout.write(self.style.SUCCESS('\n✓ Done! All cached fields have been populated.'))

