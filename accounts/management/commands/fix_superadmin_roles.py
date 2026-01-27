from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import UserProfile


class Command(BaseCommand):
    help = "Fix all existing superusers to have SUPER_ADMIN role in UserProfile"

    def handle(self, *args, **kwargs):
        superusers = User.objects.filter(is_superuser=True)

        updated_count = 0

        for user in superusers:
            profile, _ = UserProfile.objects.get_or_create(user=user)

            if profile.role != 'SUPER_ADMIN':
                profile.role = 'SUPER_ADMIN'
                profile.user_username = user.username
                profile.user_email = user.email
                profile.save()
                updated_count += 1
                self.stdout.write(self.style.SUCCESS(f"Updated: {user.username}"))

        self.stdout.write(self.style.SUCCESS(f"Done. Updated {updated_count} superusers."))