"""
Email domain validation utilities for organizations.

This module provides functions to validate that user emails match
an organization's email domain for security purposes.
"""

from django.core.exceptions import ValidationError
import re


def validate_organization_email(email, organization, firstname=None, lastname=None):
    """
    Validate that an email address belongs to the organization's domain and matches format pattern.
    
    Supports:
    - All TLDs (.com, .ng, .sg, .co.uk, etc.)
    - Different local parts (staff@, health@, admin@, etc.)
    - Subdomains (staff.upperlinkllc.com, health.upperlinkllc.com, etc.)
    
    The domain part (after @) must match exactly OR be a subdomain of the organization domain.
    The local part (before @) can be anything.
    
    Args:
        email: Email address to validate (str)
        organization: Organization instance to validate against
        firstname: Optional first name for format pattern validation
        lastname: Optional last name for format pattern validation
        
    Returns:
        bool: True if email is valid for the organization
        
    Raises:
        ValidationError: If email doesn't match organization domain or format
        
    Examples:
        >>> org = Organization(email_domain="upperlinkllc.com")
        >>> validate_organization_email("fiyin.akano@upperlinkllc.com", org)  # Exact match
        True
        >>> validate_organization_email("staff@upperlinkllc.com", org)  # Exact match, different local part
        True
        >>> validate_organization_email("health@upperlinkllc.com", org)  # Exact match
        True
        >>> validate_organization_email("user@staff.upperlinkllc.com", org)  # Subdomain match
        True
        >>> validate_organization_email("admin@health.upperlinkllc.com", org)  # Subdomain match
        True
        >>> validate_organization_email("user@gmail.com", org)
        ValidationError: Email must belong to organization domain
        
        >>> org_ng = Organization(email_domain="upperlink.ng")
        >>> validate_organization_email("john.doe@upperlink.ng", org_ng)  # Exact match
        True
        >>> validate_organization_email("admin@upperlink.ng", org_ng)  # Exact match
        True
        >>> validate_organization_email("user@staff.upperlink.ng", org_ng)  # Subdomain match
        True
        
        >>> org_sg = Organization(email_domain="upperlinkpte.sg")
        >>> validate_organization_email("manager@upperlinkpte.sg", org_sg)  # Exact match
        True
        >>> validate_organization_email("user@admin.upperlinkpte.sg", org_sg)  # Subdomain match
        True
    """
    if not email:
        raise ValidationError("Email address is required.")
    
    if not organization.email_domain:
        # If no domain is set, allow any email (backward compatibility)
        # But warn that this is less secure
        return True
    
    # Validate domain (handles all TLDs: .com, .ng, .sg, etc.)
    # Different local parts (staff@, health@, admin@) are all valid as long as domain matches
    if not organization.validate_email_domain(email):
        raise ValidationError(
            f"Email '{email}' does not match the organization's email domain "
            f"('{organization.email_domain}'). Only emails from this domain "
            f"can be added as staff members for security purposes."
        )
    
    # Validate format pattern if specified
    if organization.email_format_pattern:
        is_valid, error_msg = organization.validate_email_format(email, firstname, lastname)
        if not is_valid:
            raise ValidationError(error_msg or "Email format doesn't match organization's pattern.")
    
    return True


def is_email_valid_for_organization(email, organization, firstname=None, lastname=None):
    """
    Check if an email is valid for an organization (non-raising version).
    
    Args:
        email: Email address to check (str)
        organization: Organization instance to check against
        firstname: Optional first name for format pattern validation
        lastname: Optional last name for format pattern validation
        
    Returns:
        tuple: (is_valid: bool, error_message: str or None)
    """
    try:
        validate_organization_email(email, organization, firstname, lastname)
        return True, None
    except ValidationError as e:
        return False, str(e)


def extract_email_domain(email):
    """
    Extract the domain part from an email address.
    
    Args:
        email: Email address (str)
        
    Returns:
        str: Domain part of email, or None if invalid
        
    Examples:
        >>> extract_email_domain("user@example.com")
        'example.com'
        >>> extract_email_domain("invalid-email")
        None
    """
    if not email or '@' not in email:
        return None
    
    return email.split('@')[1].strip().lower()

