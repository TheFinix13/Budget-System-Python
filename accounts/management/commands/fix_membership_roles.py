"""
Management command to fix user roles and create users for existing organizations.

Usage:
    python manage.py fix_user_roles

CRITICAL FIX: This script now correctly performs the role reversal correction:
1. Reverts mistakenly elevated non-SUPER_ADMIN ORG_CREATORs back to ORG_ADMIN.
2. Elevates rightful SUPER_ADMIN ORG_ADMINs to ORG_CREATOR.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
import secrets
from accounts.models import UserProfile, OrganizationMembership
from organizations.models import Organization
from django.db.models import F  # Used for field updates


class Command(BaseCommand):
    help = 'Fix user roles: Set admin user to SUPER_ADMIN, correct role reversal errors in memberships, and ensure organization owners are correctly mapped.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--admin-email',
            type=str,
            default='admin@budgetv3.com',
            help='Email of the admin user to set as SUPER_ADMIN',
        )
        parser.add_argument(
            '--admin-username',
            type=str,
            default='admin',
            help='Username of the admin user to set as SUPER_ADMIN',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Run without making changes (dry run)',
        )

    def handle(self, *args, **options):
        admin_email = options['admin_email']
        admin_username = options['admin_username']
        dry_run = options['dry_run']

        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN MODE - No changes will be made'))

        # 1. Fix admin user to SUPER_ADMIN (ensures profile is ready for role check)
        admin_user = None
        try:
            admin_user = User.objects.get(username=admin_username)
            profile, created = UserProfile.objects.get_or_create(user=admin_user)

            if profile.role != 'SUPER_ADMIN':
                if not dry_run:
                    profile.role = 'SUPER_ADMIN'
                    profile.save()
                    self.stdout.write(
                        self.style.SUCCESS(f'✓ Set user "{admin_username}" ({admin_email}) role to SUPER_ADMIN')
                    )
                else:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Would set user "{admin_username}" ({admin_email}) role to SUPER_ADMIN in DRY RUN.')
                    )
            else:
                self.stdout.write(
                    self.style.SUCCESS(f'✓ User "{admin_username}" already has SUPER_ADMIN role')
                )
        except User.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'✗ User with username "{admin_username}" not found. Cannot proceed.')
            )
            return

        # --- 2. CRITICAL: Role Reversal Correction ---

        self.stdout.write(self.style.SUCCESS('\nStarting critical Organization Membership role correction...'))

        # Step 2a: Downgrade mistakenly elevated ORG_CREATORs back to ORG_ADMIN.
        # This targets members whose membership role is ORG_CREATOR, but whose global profile role is NOT SUPER_ADMIN.
        mistaken_creators = OrganizationMembership.objects.filter(
            role='ORG_CREATOR'
        ).exclude(
            user__profile__role='SUPER_ADMIN'
        )

        downgrade_count = mistaken_creators.count()
        self.stdout.write(self.style.WARNING(f'Found {downgrade_count} memberships mistakenly set to ORG_CREATOR.'))

        if downgrade_count > 0 and not dry_run:
            mistaken_creators.update(
                role='ORG_ADMIN',
                updated_at=timezone.now()
            )
            self.stdout.write(self.style.SUCCESS(f'✓ Successfully reverted {downgrade_count} roles to ORG_ADMIN.'))
        elif downgrade_count > 0 and dry_run:
            self.stdout.write(self.style.WARNING(f'Would revert {downgrade_count} roles to ORG_ADMIN in DRY RUN.'))

        # Step 2b: Elevate rightful ORG_CREATORs (global SUPER_ADMINs) who are still ORG_ADMIN.
        # This targets members whose global profile role IS SUPER_ADMIN, but whose membership role is ORG_ADMIN.
        rightful_creators = OrganizationMembership.objects.filter(
            role='ORG_ADMIN',
            user__profile__role='SUPER_ADMIN'
        )

        elevate_count = rightful_creators.count()
        self.stdout.write(self.style.WARNING(f'Found {elevate_count} memberships that should be ORG_CREATOR.'))

        if elevate_count > 0 and not dry_run:
            rightful_creators.update(
                role='ORG_CREATOR',
                updated_at=timezone.now()
            )
            self.stdout.write(self.style.SUCCESS(f'✓ Successfully updated {elevate_count} roles to ORG_CREATOR.'))
        elif elevate_count > 0 and dry_run:
            self.stdout.write(self.style.WARNING(f'Would update {elevate_count} roles to ORG_CREATOR in DRY RUN.'))

        # --- End of Role Reversal Correction ---

        # 3. Ensure organization owners and memberships are correct
        organizations = Organization.objects.filter(is_active=True)
        self.stdout.write(
            self.style.SUCCESS(
                f'\nProcessing {organizations.count()} organizations for membership synchronization...\n')
        )

        for org in organizations:
            org_email = org.email
            if not org_email:
                self.stdout.write(
                    self.style.WARNING(f'⚠ Organization "{org.name}" has no email, skipping')
                )
                continue

            try:
                # Find the user by organization email
                org_user = User.objects.get(email=org_email)

                # Ensure UserProfile exists (will also trigger cached field update)
                profile, created_profile = UserProfile.objects.get_or_create(user=org_user)

                # Determine intended role based on user's global status
                is_super = profile.role == 'SUPER_ADMIN'
                # Org owners/creators are ORG_CREATOR if SUPER_ADMIN, otherwise ORG_ADMIN (or ORG_CREATOR if that is the desired default for new organization owners)
                # Since the model defines ORG_CREATOR for the admin who created the org, we'll use that if they are a SUPER_ADMIN.
                intended_membership_role = 'ORG_CREATOR' if is_super else 'ORG_ADMIN'

                # 3a. Use get_or_create to prevent duplicates (handles issue 3)
                membership, created_membership = OrganizationMembership.objects.get_or_create(
                    user=org_user,
                    organization=org,
                    defaults={
                        'role': intended_membership_role,
                        'is_active': True,
                        'invited_by': admin_user
                    }
                )

                if created_membership:
                    log_style = self.style.SUCCESS
                    log_msg = f'✓ Created NEW membership for "{org_user.username}" in "{org.name}" with {intended_membership_role} role.'
                else:
                    log_style = self.style.SUCCESS
                    log_msg = f'✓ Membership found for "{org_user.username}" in "{org.name}".'

                # 3b. Update role if it doesn't match the intended role (post-creation update)
                if membership.role != intended_membership_role:
                    if not dry_run:
                        membership.role = intended_membership_role
                        membership.is_active = True
                        membership.save()
                        self.stdout.write(
                            self.style.SUCCESS(f'  -> Updated existing membership role to {intended_membership_role}.'))
                    else:
                        self.stdout.write(self.style.WARNING(
                            f'  -> Would update existing membership role to {intended_membership_role} in DRY RUN.'))

                self.stdout.write(log_style(log_msg))

                # 3c. Ensure global profile role is at least ORG_ADMIN if they own an organization
                # This only upgrades 'USER' to 'ORG_ADMIN' if they are not already 'SUPER_ADMIN'
                if profile.role == 'USER' and intended_membership_role in ['ORG_ADMIN', 'ORG_CREATOR']:
                    if not dry_run:
                        profile.role = 'ORG_ADMIN'
                        profile.save()
                        self.stdout.write(self.style.SUCCESS(f'  -> Updated profile role to ORG_ADMIN.'))
                    else:
                        self.stdout.write(
                            self.style.WARNING(f'  -> Would update profile role to ORG_ADMIN in DRY RUN.'))

                # 3d. Set primary organization if not set
                if not profile.primary_organization:
                    if not dry_run:
                        profile.primary_organization = org
                        profile.save()
                        self.stdout.write(self.style.SUCCESS(f'  -> Set primary organization.'))
                    else:
                        self.stdout.write(self.style.WARNING(f'  -> Would set primary organization in DRY RUN.'))

            except User.DoesNotExist:
                # Create new user for the organization email
                username = org_email.split('@')[0]
                base_username = username
                counter = 1
                while User.objects.filter(username=username).exists():
                    username = f"{base_username}{counter}"
                    counter += 1

                if not dry_run:
                    temp_password = secrets.token_urlsafe(32)
                    org_user = User.objects.create_user(
                        username=username,
                        email=org_email,
                        password=temp_password,
                        is_active=False
                    )

                    profile, created_profile = UserProfile.objects.get_or_create(user=org_user)
                    profile.role = 'ORG_ADMIN'
                    profile.primary_organization = org
                    profile.save()

                    OrganizationMembership.objects.create(
                        user=org_user,
                        organization=org,
                        role='ORG_ADMIN',
                        is_active=True,
                        invited_by=admin_user
                    )

                    self.stdout.write(
                        self.style.SUCCESS(
                            f'✓ Created new user "{username}" for "{org.name}" ({org_email}) with ORG_ADMIN role.'
                        )
                    )
                else:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Would create new user "{username}" for "{org.name}" ({org_email}) in DRY RUN.'
                        )
                    )

        self.stdout.write(self.style.SUCCESS('\n✓ All backend fixes and migrations complete!'))