"""
Management command to populate email_domain for existing organizations.

This command extracts the email domain from each organization's contact email
and populates the email_domain field for backward compatibility and security.
"""

from django.core.management.base import BaseCommand
from organizations.models import Organization


class Command(BaseCommand):
    help = 'Populates email_domain field for existing organizations by extracting domain from contact email.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Do not save changes to the database, just show what would be done.',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        self.stdout.write(self.style.SUCCESS(f"Starting email domain population (Dry Run: {dry_run})..."))

        organizations = Organization.objects.filter(email_domain__isnull=True).exclude(email__isnull=True).exclude(email='')
        total_count = organizations.count()
        updated_count = 0

        if total_count == 0:
            self.stdout.write(self.style.SUCCESS("No organizations need email domain updates. All organizations already have email_domain set."))
            return

        self.stdout.write(f"\nFound {total_count} organization(s) without email_domain.\n")

        for org in organizations:
            if not org.email or '@' not in org.email:
                self.stdout.write(self.style.WARNING(f"  - Skipping '{org.name}': Invalid or missing email address."))
                continue

            # Extract domain from email
            extracted_domain = org.email.split('@')[1].strip()
            
            self.stdout.write(f"  - Organization: {org.name}")
            self.stdout.write(f"    Contact Email: {org.email}")
            self.stdout.write(f"    Extracted Domain: {extracted_domain}")

            if not dry_run:
                org.email_domain = extracted_domain
                org.save()
                self.stdout.write(self.style.SUCCESS(f"    ✓ Email domain set to '{extracted_domain}'"))
            else:
                self.stdout.write(self.style.WARNING(f"    [DRY RUN] Would set email_domain to '{extracted_domain}'"))
            
            updated_count += 1
            self.stdout.write("")

        self.stdout.write(self.style.SUCCESS(
            f"\nEmail domain population completed. "
            f"Updated {updated_count} out of {total_count} organization(s) (Dry Run: {dry_run})."
        ))

