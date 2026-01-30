"""
Send verification emails to org-contact users so they can complete their profile and sign in.
Use --emails to target specific addresses, or --org-admins to send to all org admins (first org contacts).
"""
from django.core.management.base import BaseCommand
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import get_user_model

from accounts.models import AccountVerificationToken, UserProfile

User = get_user_model()


class Command(BaseCommand):
    help = (
        'Send verification emails to org-contact users. '
        'Use --emails for specific addresses or --org-admins for all org admins (excludes SUPER_ADMIN).'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--emails',
            type=str,
            default='',
            help='Comma-separated list of email addresses to send verification to (e.g. a@x.com,b@y.com)',
        )
        parser.add_argument(
            '--org-admins',
            action='store_true',
            help='Send to all users whose profile role is ORG_ADMIN (first org contacts). Skips SUPER_ADMIN.',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Only print what would be sent; do not create tokens or send emails.',
        )

    def handle(self, *args, **options):
        emails_arg = (options['emails'] or '').strip()
        org_admins = options['org_admins']
        dry_run = options['dry_run']

        if not emails_arg and not org_admins:
            self.stdout.write(
                self.style.ERROR('Provide --emails=... and/or --org-admins. Use --help for usage.')
            )
            return

        users_to_send = []

        if emails_arg:
            for email in [e.strip() for e in emails_arg.split(',') if e.strip()]:
                try:
                    user = User.objects.get(email__iexact=email)
                    users_to_send.append(user)
                except User.DoesNotExist:
                    self.stdout.write(self.style.WARNING(f'User not found for email: {email}'))

        if org_admins:
            # All users with profile.role == ORG_ADMIN (exclude SUPER_ADMIN / SYSTEM_ADMIN)
            for profile in UserProfile.objects.filter(role='ORG_ADMIN').select_related('user'):
                u = profile.user
                if u not in users_to_send:
                    users_to_send.append(u)

        if not users_to_send:
            self.stdout.write(self.style.WARNING('No users to send verification emails to.'))
            return

        from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@budgetv3.com')

        for user in users_to_send:
            email = user.email
            # Get org name for email body (first membership)
            org_name = 'your organization'
            membership = user.organization_memberships.filter(is_active=True).select_related('organization').first()
            if membership:
                org_name = membership.organization.name

            if dry_run:
                self.stdout.write(
                    self.style.SUCCESS(f'[DRY RUN] Would send verification email to: {email} (org: {org_name})')
                )
                continue

            # Remove existing token so we can create a new one (OneToOne: one token per user)
            AccountVerificationToken.objects.filter(user=user).delete()
            verification = AccountVerificationToken.objects.create(user=user)
            verify_url = verification.get_verify_url()

            try:
                send_mail(
                    subject=f'Verify your account – {org_name}',
                    message=f'''Your organization "{org_name}" has been set up in Budget System V3.

Use the link below to verify your email and complete your account (username, name, password, and role). You will then be able to sign in as the organization administrator.

{verify_url}

This link expires in 7 days.

If you did not request this, please ignore this email.
''',
                    from_email=from_email,
                    recipient_list=[email],
                    fail_silently=False,
                )
                self.stdout.write(self.style.SUCCESS(f'Sent verification email to: {email}'))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'Failed to send to {email}: {e}'))

        if not dry_run and users_to_send:
            self.stdout.write(
                self.style.SUCCESS(
                    f'\nDone. With console email backend, check the terminal for the verification links.'
                )
            )
