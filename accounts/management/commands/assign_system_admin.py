"""
Management command to assign SYSTEM_ADMIN role to a user.
Usage: python manage.py assign_system_admin <email_or_username>
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db.models import Q
from accounts.models import UserProfile


class Command(BaseCommand):
    help = 'Assign SYSTEM_ADMIN role to a user by email or username'

    def add_arguments(self, parser):
        parser.add_argument(
            'email_or_username',
            type=str,
            help='Email address or username of the user to assign SYSTEM_ADMIN role'
        )

    def handle(self, *args, **options):
        email_or_username = options['email_or_username']
        
        try:
            # Try to find user by email or username
            user = User.objects.filter(
                Q(email=email_or_username) | Q(username=email_or_username)
            ).first()
            
            if not user:
                self.stdout.write(
                    self.style.ERROR(f'User with email/username "{email_or_username}" not found.')
                )
                return
            
            # Get or create user profile
            profile, created = UserProfile.objects.get_or_create(user=user)
            
            # Store old role for display
            old_role = profile.role
            
            # Assign SYSTEM_ADMIN role
            profile.role = 'SYSTEM_ADMIN'
            profile.save()
            
            if created:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Successfully created profile and assigned SYSTEM_ADMIN role to user "{user.email}" (username: {user.username})'
                    )
                )
            else:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Successfully changed role from "{old_role}" to SYSTEM_ADMIN for user "{user.email}" (username: {user.username})'
                    )
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error assigning SYSTEM_ADMIN role: {str(e)}')
            )

