import uuid
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
from django.utils import timezone


class OrganizationType(models.Model):
    """
    Defines different types of organizations and their default presets.
    """
    ORGANIZATION_TYPES = [
        ('PRIVATE_COMPANY', 'Private Company'),
        ('BANK', 'Bank/Financial Institution'),
        ('GOVERNMENT', 'Governmental Body'),
        ('SCHOOL', 'School/Educational Institution'),
        ('CLINIC', 'Clinic/Healthcare Facility'),
        ('NONPROFIT', 'Non-Profit Organization'),
    ]
    
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=50, unique=True, choices=ORGANIZATION_TYPES)
    description = models.TextField(blank=True)
    
    # Default presets stored as JSON
    default_departments = models.JSONField(
        default=list,
        help_text="List of default department names for this organization type"
    )
    default_budget_categories = models.JSONField(
        default=list,
        help_text="List of default budget categories for this organization type"
    )
    required_fields = models.JSONField(
        default=list,
        help_text="List of required field names for this organization type"
    )
    fiscal_year_template = models.JSONField(
        default=dict,
        help_text="Default fiscal year settings (start_month, end_month, etc.)"
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Organization Type"
        verbose_name_plural = "Organization Types"
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Organization(models.Model):
    """
    Main organization model representing different types of organizations.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization_type = models.ForeignKey(
        OrganizationType,
        on_delete=models.PROTECT,
        related_name='organizations'
    )
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True, blank=True)
    
    # Registration and identification
    registration_number = models.CharField(
        max_length=100,
        unique=True,
        help_text="Unique registration/tax ID number"
    )
    
    # Branding (optional)
    logo = models.ImageField(
        upload_to='organizations/logos/',
        blank=True,
        null=True,
        help_text='Organization logo (shown on verify/sign-in pages)',
    )

    # Contact information
    email = models.EmailField()
    phone = models.CharField(
        max_length=20,
        validators=[RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed.")]
    )
    
    # Email domain for staff validation
    email_domain = models.CharField(
        max_length=255,
        help_text="Organization's email domain (e.g., 'upperlinkllc.com', 'ACCESSBANKPLC.com'). Staff emails must match this domain for security.",
        blank=True,
        null=True
    )
    
    # Email format pattern (optional)
    email_format_pattern = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Optional email format pattern (e.g., '{firstname}.{lastname}@domain.com'). Leave blank for flexible format."
    )
    
    # Address
    address = models.TextField()
    city = models.CharField(max_length=100)
    state_province = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default='United States')
    postal_code = models.CharField(max_length=20)
    
    # Fiscal year settings
    fiscal_year_start = models.DateField()
    fiscal_year_end = models.DateField()
    
    # Organization settings
    default_currency = models.CharField(
        max_length=3,
        default='USD',
        help_text="ISO currency code (e.g., USD, EUR, GBP)"
    )
    timezone = models.CharField(
        max_length=50,
        default='America/New_York',
        help_text="Organization timezone"
    )
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_organizations'
    )
    created_by_username = models.CharField(max_length=150, blank=True, help_text="Cached username for DB lookup.")

    
    # Additional metadata (organization-specific data)
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional organization-specific data stored as JSON"
    )
    
    class Meta:
        verbose_name = "Organization"
        verbose_name_plural = "Organizations"
        ordering = ['name']
        indexes = [
            models.Index(fields=['organization_type']),
            models.Index(fields=['is_active']),
            models.Index(fields=['created_at']),
            models.Index(fields=['email']),  # For quick lookups by email
            models.Index(fields=['registration_number']),  # For quick lookups by registration
        ]
    
    def __str__(self):
        return f"{self.name} ({self.email}) - {self.organization_type.name}"
    
    @property
    def admin_email(self):
        """Return organization email - this is the admin email for the org"""
        return self.email
    
    @property
    def creator_username(self):
        """Return creator's username (from cached field or relationship)"""
        return self.created_by_username or (self.created_by.username if self.created_by else None)
    
    @property
    def creator_email(self):
        """Return creator's email (from cached field or relationship)"""
        return self.created_by_email or (self.created_by.email if self.created_by else None)
    
    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            base_slug = slugify(self.name)
            self.slug = base_slug
            # Ensure uniqueness
            counter = 1
            while Organization.objects.filter(slug=self.slug).exclude(pk=self.pk).exists():
                self.slug = f"{base_slug}-{counter}"
                counter += 1
        
        # Auto-detect email domain if not set
        if not self.email_domain and self.email and '@' in self.email:
            self.email_domain = self.email.split('@')[1].strip()
        
        # Populate cached fields from foreign key relationships
        if self.created_by_id:
            try:
                self.created_by_username = self.created_by.username
                self.created_by_email = self.created_by.email
            except User.DoesNotExist:
                pass  # User was deleted, keep existing cached values
        
        super().save(*args, **kwargs)
    
    def get_current_fiscal_year(self):
        """Get the current fiscal year based on fiscal_year_start and fiscal_year_end"""
        today = timezone.now().date()
        fiscal_year_start = self.fiscal_year_start.replace(year=today.year)
        
        # Handle fiscal years that span calendar years
        if self.fiscal_year_start.month > self.fiscal_year_end.month:
            if today < fiscal_year_start:
                fiscal_year_start = fiscal_year_start.replace(year=today.year - 1)
            fiscal_year_end = self.fiscal_year_end.replace(year=fiscal_year_start.year + 1)
        else:
            fiscal_year_end = self.fiscal_year_end.replace(year=today.year)
        
        return {
            'start': fiscal_year_start,
            'end': fiscal_year_end
        }
    
    def validate_email_domain(self, email):
        """
        Validate if an email address belongs to this organization's domain.
        
        IMPORTANT: All email addresses MUST have an "@" symbol (standard format: localpart@domain)
        Examples: "john.doe@upperlink.ng", "staff@upperlinkllc.com", "all-employees@company.com"
        
        Supports:
        - All TLDs (.com, .ng, .sg, .co.uk, etc.)
        - Different local parts (john.doe@, staff@, all-employees@, etc.)
        - Subdomains in domain part (user@staff.upperlinkllc.com, admin@health.upperlink.ng, etc.)
        
        The domain part (after @) must match exactly OR be a subdomain of the organization domain.
        The local part (before @) can be anything (individual names, distribution lists, aliases, etc.)
        
        Args:
            email: Email address to validate (str) - MUST contain "@" symbol
            
        Returns:
            bool: True if email matches organization domain or is a subdomain, False otherwise
            
        Examples:
            - Organization domain: "upperlinkllc.com"
            - Valid: "fiyin.akano@upperlinkllc.com" -> True (individual email, exact match)
            - Valid: "staff@upperlinkllc.com" -> True (distribution list/alias, exact match)
            - Valid: "all-employees@upperlinkllc.com" -> True (mailing list, exact match)
            - Valid: "health@upperlinkllc.com" -> True (department email, exact match)
            - Valid: "user@staff.upperlinkllc.com" -> True (subdomain in domain part)
            - Valid: "admin@health.upperlinkllc.com" -> True (subdomain in domain part)
            - Invalid: "user@gmail.com" -> False (different domain)
            - Invalid: "staff.upperlinkllc.com" -> False (missing @ symbol - not a valid email)
            
            - Organization domain: "staff.upperlinkllc.com" (subdomain as org domain)
            - Valid: "user@staff.upperlinkllc.com" -> True (exact match)
            - Valid: "admin@upperlinkllc.com" -> True (reverse: base domain matches subdomain org)
            - Valid: "health@health.staff.upperlinkllc.com" -> True (subdomain of org domain)
            - Invalid: "user@gmail.com" -> False
            
            - Organization domain: "upperlink.ng"
            - Valid: "john.doe@upperlink.ng" -> True (exact match)
            - Valid: "admin@upperlink.ng" -> True (exact match)
            - Valid: "user@staff.upperlink.ng" -> True (subdomain match)
            - Invalid: "user@upperlink.com" -> False (different TLD)
            
            - Organization domain: "upperlinkpte.sg"
            - Valid: "manager@upperlinkpte.sg" -> True (exact match)
            - Valid: "user@admin.upperlinkpte.sg" -> True (subdomain match)
            - Invalid: "user@upperlinkpte.com" -> False
        """
        if not self.email_domain:
            # If no domain is set, allow any email (backward compatibility)
            return True
        
        # All email addresses MUST have "@" symbol (standard email format: localpart@domain)
        # Examples: "john.doe@upperlink.ng", "staff@company.com", "all-employees@org.com"
        if not email or '@' not in email:
            return False
        
        # Extract domain from email (case-insensitive comparison)
        # This handles all TLDs: .com, .ng, .sg, .co.uk, etc.
        email_domain = email.split('@')[1].lower().strip()
        org_domain = self.email_domain.lower().strip()
        
        # Exact match
        if email_domain == org_domain:
            return True
        
        # Subdomain match: email domain is a subdomain of org domain
        # e.g., "staff.upperlinkllc.com" matches org domain "upperlinkllc.com"
        if email_domain.endswith('.' + org_domain):
            return True
        
        # Reverse subdomain match: org domain is a subdomain of email domain
        # e.g., org domain "staff.upperlinkllc.com" matches email "user@upperlinkllc.com"
        if org_domain.endswith('.' + email_domain):
            return True
        
        return False
    
    def validate_email_format(self, email, firstname=None, lastname=None):
        """
        Validate email format against organization's pattern if specified.
        
        Args:
            email: Email address to validate (str)
            firstname: Optional first name for pattern matching
            lastname: Optional last name for pattern matching
            
        Returns:
            tuple: (is_valid: bool, error_message: str or None)
            
        Examples:
            - Pattern: "{firstname}.{lastname}@domain.com"
            - Valid: "john.doe@domain.com" with firstname="John", lastname="Doe" -> (True, None)
            - Invalid: "jdoe@domain.com" -> (False, "Email format doesn't match pattern")
        """
        if not self.email_format_pattern:
            # No pattern specified - format is flexible
            return True, None
        
        if not email or '@' not in email:
            return False, "Invalid email format"
        
        # Extract local part (before @)
        local_part = email.split('@')[0].lower()
        domain_part = email.split('@')[1].lower()
        
        # Check domain matches
        if not self.validate_email_domain(email):
            return False, f"Email domain '{domain_part}' doesn't match organization domain"
        
        # If pattern uses placeholders, validate against them
        pattern = self.email_format_pattern.lower()
        
        # Simple pattern matching - check if pattern matches
        # Replace placeholders with actual values if provided
        if firstname and lastname:
            expected_local = pattern.split('@')[0]
            expected_local = expected_local.replace('{firstname}', firstname.lower())
            expected_local = expected_local.replace('{lastname}', lastname.lower())
            expected_local = expected_local.replace('{f}', firstname[0].lower() if firstname else '')
            expected_local = expected_local.replace('{l}', lastname[0].lower() if lastname else '')
            
            if local_part == expected_local:
                return True, None
            else:
                return False, f"Email format should match pattern: {self.email_format_pattern}"
        
        # If no name provided, just check if pattern structure matches (basic validation)
        # This is a simplified check - full validation requires names
        return True, None
    
    def extract_email_domain_from_email(self):
        """
        Automatically extract and set email_domain from the organization's contact email.
        This is a helper method that can be called during organization creation.
        """
        if self.email and '@' in self.email:
            domain = self.email.split('@')[1]
            if not self.email_domain:
                self.email_domain = domain
            return domain
        return None
