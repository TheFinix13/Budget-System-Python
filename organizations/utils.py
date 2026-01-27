from django.utils import timezone
from datetime import date
from .models import Organization, OrganizationType
from departments.models import Department


def create_organization_with_defaults(
    organization_type_code,
    name,
    registration_number,
    email,
    phone,
    address,
    city,
    state_province,
    country,
    postal_code,
    created_by,
    metadata=None,
    fiscal_year_start=None,
    fiscal_year_end=None,
    default_currency='USD',
    timezone_name='America/New_York',
    departments_override=None,
    email_domain=None,
):
    """
    Create an organization with default departments based on organization type.
    
    Args:
        organization_type_code: Code of the organization type (e.g., 'PRIVATE_COMPANY')
        name: Organization name
        registration_number: Unique registration number
        email: Contact email
        phone: Contact phone
        address: Physical address
        city: City
        state_province: State or province
        country: Country
        postal_code: Postal code
        created_by: User who is creating the organization
        metadata: Optional additional metadata (dict)
        fiscal_year_start: Optional fiscal year start date (defaults to org type template)
        fiscal_year_end: Optional fiscal year end date (defaults to org type template)
        default_currency: Currency code (default: 'USD')
        timezone_name: Timezone (default: 'America/New_York')
        departments_override: Optional list of department names to use instead of defaults
        email_domain: Optional email domain for staff validation (auto-detected from email if not provided)
    
    Returns:
        tuple: (Organization instance, list of created departments)
    """
    try:
        org_type = OrganizationType.objects.get(code=organization_type_code, is_active=True)
    except OrganizationType.DoesNotExist:
        raise ValueError(f"Organization type with code '{organization_type_code}' not found")
    
    # Get fiscal year from template if not provided
    if not fiscal_year_start or not fiscal_year_end:
<<<<<<< HEAD
        template = org_type.fiscal_year_template or {}
=======
        template = org_type.fiscal_year_template
>>>>>>> fca462843758706584c256c52ce188cb8684abac
        current_year = timezone.now().year
        
        if template.get('default_type') == 'fiscal_year':
            # Fiscal year spans two calendar years
            start_month = template.get('start_month', 7)
            start_day = template.get('start_day', 1)
            end_month = template.get('end_month', 6)
            end_day = template.get('end_day', 30)
            
            fiscal_year_start = date(current_year, start_month, start_day)
            fiscal_year_end = date(current_year + 1, end_month, end_day)
        else:
            # Calendar year
            start_month = template.get('start_month', 1)
            start_day = template.get('start_day', 1)
            end_month = template.get('end_month', 12)
            end_day = template.get('end_day', 31)
            
            fiscal_year_start = date(current_year, start_month, start_day)
            fiscal_year_end = date(current_year, end_month, end_day)
<<<<<<< HEAD

    # Auto-detect email domain if not provided
    if not email_domain and email and '@' in email:
        email_domain = email.split('@')[1].strip()

    # Create the organization
    organization = Organization.objects.create(
        organization_type=org_type,
        name=name,
        registration_number=registration_number,
        email=email,
        email_domain=email_domain,
        phone=phone,
        address=address,
        city=city,
        state_province=state_province,
        country=country,
        postal_code=postal_code,
        fiscal_year_start=fiscal_year_start,
        fiscal_year_end=fiscal_year_end,
        default_currency=default_currency,
        timezone=timezone_name,
        created_by=created_by,
        metadata=metadata or {}
    )
    
    # Note: email_format_pattern is handled separately in the view
=======
    
            # Auto-detect email domain if not provided
            if not email_domain and email and '@' in email:
                email_domain = email.split('@')[1].strip()
            
            # Create the organization
            organization = Organization.objects.create(
                organization_type=org_type,
                name=name,
                registration_number=registration_number,
                email=email,
                email_domain=email_domain,
                phone=phone,
                address=address,
                city=city,
                state_province=state_province,
                country=country,
                postal_code=postal_code,
                fiscal_year_start=fiscal_year_start,
                fiscal_year_end=fiscal_year_end,
                default_currency=default_currency,
                timezone=timezone_name,
                created_by=created_by,
                metadata=metadata or {}
            )
            
            # Note: email_format_pattern is handled separately in the view
>>>>>>> fca462843758706584c256c52ce188cb8684abac
    
    # Create default departments
    created_departments = []
    department_source = org_type.default_departments
    if departments_override is not None:
        department_source = departments_override
    department_source = department_source or []
    
    for dept_data in department_source:
        # Handle both old format (string) and new format (dict)
        if isinstance(dept_data, dict):
            clean_name = (dept_data.get('name') or '').strip()
            is_administrative = dept_data.get('is_administrative', False)
            default_code = dept_data.get('code', '').strip()
            description = dept_data.get('description', '').strip()
        else:
            # Legacy format: just a string
            clean_name = (dept_data or '').strip()
            # Fallback logic for legacy format
            is_administrative = clean_name.lower() in ['administration', 'admin', 'finance', 'finance & accounting']
            default_code = ''
            description = ''
        
        if not clean_name:
            continue
        
        # Generate code: use provided code or generate from name
        if default_code:
            base_code = default_code.upper().replace(' ', '_')
        else:
            # Generate code from name
            base_code = clean_name.upper().replace(' ', '_').replace('&', '').replace('/', '_')[:45]
        
        code = base_code or 'DEPT'
        suffix = 1
        while Department.objects.filter(organization=organization, code=code).exists():
            code = f"{base_code or 'DEPT'}_{suffix}"[:50]
            suffix += 1
        
        # All default departments are created as top-level (no parent) so they can have sub-departments
        department = Department.objects.create(
            organization=organization,
            name=clean_name,
            code=code,
            description=description,
            is_administrative=is_administrative,
            parent_department=None,  # Explicitly set to None - all default depts are top-level
            created_by=created_by
        )
        created_departments.append(department)
    
    return organization, created_departments

