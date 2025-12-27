from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import UserProfile


# @receiver(post_save, sender=User)
# def create_user_profile(sender, instance, created, **kwargs):
#     """Create a UserProfile whenever a User is created"""
#     if created:
#         role = 'SUPER_ADMIN' if instance.is_superuser else 'USER'
#         UserProfile.objects.create(
#             user=instance,
#             role=role
#         )
#
@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    """
    Ensures each User has a profile and keeps role in sync with Django superuser.
    """
    # Create or get the profile
    profile, _ = UserProfile.objects.get_or_create(user=instance)

    # If this is a newly created user, set initial role
    if created:
        profile.role = 'SUPER_ADMIN' if instance.is_superuser else 'USER'

    # If user becomes a superuser later (like inside Django admin)
    if instance.is_superuser and profile.role != 'SUPER_ADMIN':
        profile.role = 'SUPER_ADMIN'

    # Sync cached username/email always
    profile.user_username = instance.username
    profile.user_email = instance.email

    profile.save()

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """Save the UserProfile whenever the User is saved"""
    if hasattr(instance, 'profile'):
        instance.profile.save()
    else:
        UserProfile.objects.get_or_create(user=instance)
