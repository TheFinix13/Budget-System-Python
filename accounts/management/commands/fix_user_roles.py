"""
Management command to fix user roles and create users for existing organizations.

Usage:
    python manage.py fix_user_roles
"""

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password
import secrets
from accounts.models import UserProfile, OrganizationMembership
from organizations.models import Organization


class Command(BaseCommand):
    help = 'Fix user roles: Set admin user to SUPER_ADMIN and create users for existing organizations'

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

        # Fix admin user to SUPER_ADMIN
        try:
            admin_user = User.objects.get(username=admin_username)
            
            # Ensure UserProfile exists
            profile, created = UserProfile.objects.get_or_create(user=admin_user)
            
            if profile.role != 'SUPER_ADMIN':
                if not dry_run:
                    profile.role = 'SUPER_ADMIN'
                    profile.save()
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'✓ Set user "{admin_username}" ({admin_email}) role to SUPER_ADMIN'
                        )
                    )
                else:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Would set user "{admin_username}" ({admin_email}) role to SUPER_ADMIN'
                        )
                    )
            else:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'✓ User "{admin_username}" already has SUPER_ADMIN role'
                    )
                )
        except User.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f'✗ User with username "{admin_username}" not found')
            )

        # Create users for existing organizations
        organizations = Organization.objects.filter(is_active=True)
        self.stdout.write(
            self.style.SUCCESS(f'\nProcessing {organizations.count()} organizations...\n')
        )

        for org in organizations:
            org_email = org.email
            if not org_email:
                self.stdout.write(
                    self.style.WARNING(f'⚠ Organization "{org.name}" has no email, skipping')
                )
                continue

            try:
                # Check if user exists - handle case where same email is used for multiple orgs
                org_user = User.objects.get(email=org_email)
                
                # Check if membership already exists for this organization
                existing_membership = OrganizationMembership.objects.filter(
                    user=org_user,
                    organization=org
                ).first()
                
                if existing_membership:
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'✓ User "{org_user.username}" ({org_email}) already member of "{org.name}"'
                        )
                    )
                else:
                    # User exists but not a member of this organization yet
                    self.stdout.write(
                        self.style.WARNING(
                            f'⚠ User "{org_user.username}" ({org_email}) exists, adding to "{org.name}" (multi-org user)'
                        )
                    )
                
                # Ensure UserProfile exists
                profile, created = UserProfile.objects.get_or_create(user=org_user)
                
                # Determine role: If org_user is super admin, use ORG_CREATOR; otherwise ORG_ADMIN
                try:
                    user_profile = org_user.profile
                    is_super = user_profile.role == 'SUPER_ADMIN'
                    default_role = 'ORG_CREATOR' if is_super else 'ORG_ADMIN'

                    # profile = getattr(org_user, 'profile', None)
                    # is_super = profile is not None and profile.role == 'SUPER_ADMIN'
                    # correct_role = 'ORG_CREATOR' if is_super else 'ORG_ADMIN'

                except UserProfile.DoesNotExist:
                    default_role = 'ORG_ADMIN'
                
                # Ensure OrganizationMembership exists
                membership, created = OrganizationMembership.objects.get_or_create(
                    user=org_user,
                    organization=org,
                    defaults={
                        'role': default_role,
                        'is_active': True,
                        'invited_by': admin_user if 'admin_user' in locals() else None
                    }
                )

                # Handle newly created membership
                if created:
                    if not dry_run:
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'  ✓ Created membership with {default_role} role'
                            )
                        )
                    else:
                        self.stdout.write(
                            self.style.WARNING(
                                f'  Would create membership with {default_role} role'
                            )
                        )

                # Handle existing membership with wrong role
                elif membership.role != default_role:
                    if not dry_run:
                        membership.role = default_role
                        membership.is_active = True
                        membership.save()
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'  ✓ Updated membership role to {default_role}'
                            )
                        )
                    else:
                        self.stdout.write(
                            self.style.WARNING(
                                f'  Would update membership role to {default_role}'
                            )
                        )
                
                # Update profile role if needed
                if not is_super and profile.role != 'ORG_ADMIN':
                    if not dry_run:
                        profile.role = 'ORG_ADMIN'
                        profile.save()
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'  ✓ Updated profile role to ORG_ADMIN'
                            )
                        )
                    else:
                        self.stdout.write(
                            self.style.WARNING(
                                f'  Would update profile role to ORG_ADMIN'
                            )
                        )
                
                # Set primary organization if not set
                if not profile.primary_organization:
                    if not dry_run:
                        profile.primary_organization = org
                        profile.save()
                        self.stdout.write(
                            self.style.SUCCESS(
                                f'  ✓ Set primary organization'
                            )
                        )
                    else:
                        self.stdout.write(
                            self.style.WARNING(
                                f'  Would set primary organization'
                            )
                        )

            except User.DoesNotExist:
                # Create new user
                username = org_email.split('@')[0]
                base_username = username
                counter = 1
                while User.objects.filter(username=username).exists():
                    username = f"{base_username}{counter}"
                    counter += 1
                
                if not dry_run:
                    # Generate temporary password
                    temp_password = secrets.token_urlsafe(32)
                    org_user = User.objects.create_user(
                        username=username,
                        email=org_email,
                        password=temp_password,
                        is_active=False  # Inactive until they set password
                    )
                    
                    # UserProfile is auto-created via signal, but ensure it exists
                    profile, created = UserProfile.objects.get_or_create(user=org_user)
                    profile.role = 'ORG_ADMIN'
                    profile.primary_organization = org
                    profile.save()
                    
                    # Create OrganizationMembership
                    OrganizationMembership.objects.create(
                        user=org_user,
                        organization=org,
                        role='ORG_ADMIN',
                        is_active=True,
                        invited_by=admin_user if 'admin_user' in locals() else None
                    )
                    
                    self.stdout.write(
                        self.style.SUCCESS(
                            f'✓ Created user "{username}" for "{org.name}" ({org_email})'
                        )
                    )
                else:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Would create user "{username}" for "{org.name}" ({org_email})'
                        )
                    )

        self.stdout.write(self.style.SUCCESS('\n✓ Done!'))

