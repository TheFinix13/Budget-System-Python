import uuid
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.utils import timezone
from datetime import timedelta
from organizations.models import Organization


def default_expires_at():
    """Default expiration time for invitations (7 days from now)"""
    return timezone.now() + timedelta(days=7)


class UserProfile(models.Model):
    """Extended user profile with organization and role information."""
    ROLE_CHOICES = [
        ('SYSTEM_ADMIN', 'System Administrator'),  # Can see all organizations
        ('SUPER_ADMIN', 'Super Administrator'),  # Can only see organizations they created or are members of
        ('ORG_ADMIN', 'Organization Administrator'),
        ('DEPT_ADMIN', 'Department Administrator'),
        ('USER', 'Regular User'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    primary_organization = models.ForeignKey(
        Organization, on_delete=models.SET_NULL, null=True, blank=True, related_name='primary_members'
    )
    user_username = models.CharField(max_length=150, blank=True, help_text="Cached username for DB lookup.")
    user_email = models.EmailField(max_length=255, blank=True, help_text="Cached user email for DB lookup.")

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='USER')
    phone = models.CharField(
        max_length=20, blank=True,
        validators=[RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed.")]
    )
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    is_verified = models.BooleanField(default=False, help_text="Email verification status")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"
        ordering = ['user__email']
    
    def __str__(self):
        name = self.user.get_full_name() or self.user.username
        return f"{name} ({self.user.username} / {self.user.email}) - {self.role}"

    def save(self, *args, **kwargs):
        """Populate cached fields from foreign key relationships"""
        # Populate cached fields from foreign key relationships before saving.
        if self.user_id:
            try:
                # Use cached values from the underlying User model
                self.user_username = self.user.username
                self.user_email = self.user.email
            except User.DoesNotExist:
                pass  # User was deleted, keep existing cached values
        super().save(*args, **kwargs)



    @property
    def is_system_admin(self):
        return self.role == 'SYSTEM_ADMIN'
    
    @property
    def is_super_admin(self):
        return self.role == 'SUPER_ADMIN'
    
    @property
    def is_org_admin(self):
        return self.role in ['SYSTEM_ADMIN', 'SUPER_ADMIN', 'ORG_ADMIN']


class OrganizationMembership(models.Model):
    """Represents a user's membership in an organization with specific role and department access."""
    ROLE_CHOICES = [
        ('ORG_CREATOR', 'Organization Creator'),  # Super admin who created the org (has ORG_ADMIN privileges)
        ('ORG_ADMIN', 'Organization Administrator'),
        ('DEPT_ADMIN', 'Department Administrator'),
        ('USER', 'Regular User'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='organization_memberships')
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='memberships')

    # Cached fields for easy database identification
    organization_name = models.CharField(max_length=255, blank=True,
                                         help_text="Cached organization name for DB lookup.")
    organization_email = models.EmailField(max_length=255, blank=True,
                                          help_text="Cached organization email for DB lookup.")

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='USER')
    role_title = models.CharField(
        max_length=100,
        blank=True,
        help_text='Display title in organization (e.g. MD, CTO, CEO). Optional.',
    )
    departments = models.ManyToManyField('departments.Department', related_name='members', blank=True)
    is_active = models.BooleanField(default=True)
    joined_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    invited_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='invited_memberships')
    
    class Meta:
        verbose_name = "Organization Membership"
        verbose_name_plural = "Organization Memberships"
        unique_together = ['user', 'organization']
        ordering = ['-joined_at']
        indexes = [
            models.Index(fields=['user', 'organization']),
            models.Index(fields=['organization', 'role']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        # Fallback to relationships if cached fields are not yet set
        user_id = self.user_id or (self.user.email if hasattr(self, 'user') and self.user else 'N/A')
        org_id = self.organization_name or (self.organization.name if hasattr(self, 'organization') and self.organization else 'N/A')
        return f"{user_id} - {org_id} [{self.role}]"
    
    def save(self, *args, **kwargs):
        """Populate cached fields from foreign key relationships"""
        # Always update cached fields from relationships to keep them in sync
        if self.organization_id:
            try:
                self.organization_name = self.organization.name
                self.organization_email = self.organization.email
            except Organization.DoesNotExist:
                pass  # Organization was deleted, keep existing cached values
        super().save(*args, **kwargs)
    
    @property
    def is_org_admin_or_creator(self):
        """Check if user has org admin privileges (ORG_ADMIN or ORG_CREATOR)"""
        return self.role in ['ORG_ADMIN', 'ORG_CREATOR']
    
    @property
    def effective_role(self):
        """Return the effective role for display (ORG_CREATOR shows as having ORG_ADMIN privileges)"""
        if self.role == 'ORG_CREATOR':
            return 'Organization Creator (has ORG_ADMIN privileges)'
        return self.get_role_display()


class UserInvitation(models.Model):
    """
    Model for managing user invitations with token-based signup.
    """
    ROLE_CHOICES = [
        ('SUPER_ADMIN', 'Super Administrator'),
        ('ORG_ADMIN', 'Organization Administrator'),
        ('DEPT_ADMIN', 'Department Administrator'),
        ('USER', 'Regular User'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    token = models.UUIDField(unique=True, default=uuid.uuid4, editable=False, db_index=True)
    email = models.EmailField(max_length=255, db_index=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    
    # Optional: for organization/department-specific invitations
    organization = models.ForeignKey(
        Organization, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        related_name='invitations'
    )
    department = models.ForeignKey(
        'departments.Department',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='invitations'
    )
    
    invited_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sent_invitations'
    )
    
    # Invitation status
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField(default=default_expires_at)
    used_at = models.DateTimeField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "User Invitation"
        verbose_name_plural = "User Invitations"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['token']),
            models.Index(fields=['email', 'is_active']),
            models.Index(fields=['expires_at', 'is_active']),
        ]
    
    def __str__(self):
        return f"Invitation for {self.email} as {self.get_role_display()}"
    
    @property
    def is_expired(self):
        """Check if invitation has expired"""
        return timezone.now() > self.expires_at
    
    @property
    def is_valid(self):
        """Check if invitation is valid (active, not used, not expired)"""
        return self.is_active and not self.used_at and not self.is_expired
    
    def mark_as_used(self):
        """Mark invitation as used"""
        self.is_active = False
        self.used_at = timezone.now()
        self.save()
    
    def get_signup_url(self, request=None):
        """Generate signup URL with token"""
        from django.urls import reverse
        if request:
            base_url = request.build_absolute_uri('/')
        else:
            base_url = 'http://127.0.0.1:8000/'
        return f"{base_url.rstrip('/')}{reverse('accounts:signup')}?token={self.token}"


def default_verification_expires_at():
    """Default expiration for verification links (7 days)."""
    return timezone.now() + timedelta(days=7)


class AccountVerificationToken(models.Model):
    """
    Token for organization-created accounts to verify email and set password.
    When a superuser creates an organization with a contact email, a new user
    is created (inactive). This token is sent to that email so they can set
    their password and activate their account.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='verification_token'
    )
    token = models.UUIDField(unique=True, default=uuid.uuid4, editable=False, db_index=True)
    expires_at = models.DateTimeField(default=default_verification_expires_at)
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Account Verification Token"
        verbose_name_plural = "Account Verification Tokens"
        ordering = ['-created_at']

    def __str__(self):
        return f"Verification for {self.user.email}"

    @property
    def is_expired(self):
        return timezone.now() > self.expires_at

    @property
    def is_valid(self):
        return self.used_at is None and not self.is_expired

    def mark_as_used(self):
        self.used_at = timezone.now()
        self.save(update_fields=['used_at'])

    def get_verify_url(self, request=None):
        from django.urls import reverse
        if request:
            base_url = request.build_absolute_uri('/')
        else:
            base_url = 'http://127.0.0.1:8000/'
        return f"{base_url.rstrip('/')}{reverse('accounts:verify_and_set_password')}?token={self.token}"
