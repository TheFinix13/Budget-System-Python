"""
Utility functions for adding members to organizations with email validation.
"""

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from accounts.models import OrganizationMembership, UserProfile
from .email_validation import validate_organization_email


def add_user_to_organization(user, organization, role='USER', invited_by=None, firstname=None, lastname=None):
    """
    Add a user to an organization with email domain validation.
    
    Args:
        user: User instance to add
        organization: Organization instance
        role: Role to assign (default: 'USER')
        invited_by: User who is inviting (optional)
        firstname: Optional first name for format pattern validation
        lastname: Optional last name for format pattern validation
        
    Returns:
        OrganizationMembership: The created or updated membership
        
    Raises:
        ValidationError: If email doesn't match organization domain or format
        
    Examples:
        >>> user = User.objects.get(email="john.doe@company.com")
        >>> org = Organization.objects.get(name="Company")
        >>> membership = add_user_to_organization(user, org, role='DEPT_ADMIN', firstname="John", lastname="Doe")
    """
    # Validate email against organization domain
    if user.email:
        validate_organization_email(user.email, organization, firstname, lastname)
    
    # Create or update membership
    membership, created = OrganizationMembership.objects.get_or_create(
        user=user,
        organization=organization,
        defaults={
            'role': role,
            'is_active': True,
            'invited_by': invited_by
        }
    )
    
    if not created:
        # Update existing membership
        membership.role = role
        membership.is_active = True
        if invited_by:
            membership.invited_by = invited_by
        membership.save()
    
    return membership


def invite_user_by_email(email, organization, role='USER', invited_by=None, firstname=None, lastname=None):
    """
    Invite a user to an organization by email address with validation.
    Creates the user if they don't exist.
    
    Args:
        email: Email address of the user to invite
        organization: Organization instance
        role: Role to assign (default: 'USER')
        invited_by: User who is inviting (optional)
        firstname: Optional first name for format pattern validation
        lastname: Optional last name for format pattern validation
        
    Returns:
        tuple: (user: User, membership: OrganizationMembership, created: bool)
        
    Raises:
        ValidationError: If email doesn't match organization domain or format
        
    Examples:
        >>> org = Organization.objects.get(name="Company")
        >>> user, membership, created = invite_user_by_email(
        ...     "john.doe@company.com", 
        ...     org, 
        ...     role='DEPT_ADMIN',
        ...     firstname="John",
        ...     lastname="Doe"
        ... )
    """
    # Validate email first
    validate_organization_email(email, organization, firstname, lastname)
    
    # Get or create user
    user, user_created = User.objects.get_or_create(
        email=email,
        defaults={
            'username': email.split('@')[0],  # Use email prefix as username
            'is_active': False  # Inactive until they accept invitation
        }
    )
    
    # Ensure username is unique
    if user_created:
        base_username = user.username
        counter = 1
        while User.objects.filter(username=user.username).exclude(pk=user.pk).exists():
            user.username = f"{base_username}{counter}"
            counter += 1
        user.save()
    
    # Ensure user has a profile
    if not hasattr(user, 'profile'):
        UserProfile.objects.create(user=user)
    
    # Add to organization
    membership = add_user_to_organization(user, organization, role, invited_by, firstname, lastname)
    
    return user, membership, user_created

