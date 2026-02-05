import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.urls import reverse
from django.core.mail import send_mail
from django.conf import settings
from django_countries import countries
from .models import Organization, OrganizationType
from .forms import OrganizationTypeSelectionForm, OrganizationCreateForm, OrganizationUpdateForm
from .utils import create_organization_with_defaults
from .country_states import get_states_for_country_json
from .constants import CURRENCY_CHOICES
from accounts.models import UserProfile, OrganizationMembership, AccountVerificationToken
from departments.models import Department


def is_system_admin(user):
    """Check if user is a system admin (can see all organizations)"""
    if not user.is_authenticated:
        return False
    try:
        return user.profile.role == 'SYSTEM_ADMIN'
    except UserProfile.DoesNotExist:
        return False


def is_super_admin(user):
    """Check if user is a super admin (restricted to their organizations)"""
    if not user.is_authenticated:
        return False
    try:
        return user.profile.role == 'SUPER_ADMIN'
    except UserProfile.DoesNotExist:
        return False


def can_manage_organization(user, organization):
    """Check if user can manage a specific organization"""
    if is_system_admin(user):
        return True
    if is_super_admin(user):
        # Super admin can manage if they created it or are a member
        if organization.created_by == user:
            return True
        try:
            membership = OrganizationMembership.objects.get(
                user=user,
                organization=organization,
                is_active=True
            )
            return membership.role in ['ORG_ADMIN', 'ORG_CREATOR']
        except OrganizationMembership.DoesNotExist:
            return False
    if not user.is_authenticated:
        return False
    try:
        membership = OrganizationMembership.objects.get(
            user=user,
            organization=organization,
            is_active=True
        )
        # ORG_CREATOR has the same privileges as ORG_ADMIN
        return membership.role in ['ORG_ADMIN', 'ORG_CREATOR']
    except OrganizationMembership.DoesNotExist:
        return False


def get_accessible_organizations(user):
    """Return a list of organizations the user can access"""
    if not user.is_authenticated:
        return []
    
    # System admin can see all organizations
    if is_system_admin(user):
        return list(
            Organization.objects.all()
            .select_related('organization_type')
            .order_by('name')
        )
    
    # Super admin can only see organizations they created or are members of
    if is_super_admin(user):
        # Get organizations created by this user
        created_orgs = Organization.objects.filter(
            created_by=user,
            is_active=True
        ).select_related('organization_type')
        
        # Get organizations where user is a member
        memberships = OrganizationMembership.objects.filter(
            user=user,
            is_active=True,
            organization__is_active=True
        ).select_related('organization', 'organization__organization_type')
        member_orgs = [membership.organization for membership in memberships]
        
        # Combine and remove duplicates
        org_ids = set()
        accessible_orgs = []
        for org in created_orgs:
            if org.id not in org_ids:
                org_ids.add(org.id)
                accessible_orgs.append(org)
        for org in member_orgs:
            if org.id not in org_ids:
                org_ids.add(org.id)
                accessible_orgs.append(org)
        
        # Sort by name
        accessible_orgs.sort(key=lambda x: x.name)
        return accessible_orgs
    
    # Regular users see only organizations they're members of
    memberships = OrganizationMembership.objects.filter(
        user=user,
        is_active=True,
        organization__is_active=True
    ).select_related('organization', 'organization__organization_type')
    return [membership.organization for membership in memberships]


def get_membership_counts(organization, include_org_creator=True):
    """
    Shared helper: membership counts for an organization.
    Superuser dashboard uses include_org_creator=True; staff view uses False
    so ORG_CREATOR is not exposed or recognized there.
    """
    qs = OrganizationMembership.objects.filter(
        organization=organization,
        is_active=True
    )
    counts = {
        'total': qs.count(),
        'org_admins': qs.filter(role='ORG_ADMIN').count(),
        'dept_admins': qs.filter(role='DEPT_ADMIN').count(),
        'standard_users': qs.filter(role='USER').count(),
    }
    if include_org_creator:
        counts['org_creators'] = qs.filter(role='ORG_CREATOR').count()
    return counts


@login_required
def home_dashboard(request):
    """
    Superuser / system admin dashboard at /.
     Single-org staff are redirected to /dashboard/ (organization admin dashboard) and cannot access this page.
    """
    user = request.user
    # Single-org staff must use their org home at /org/<slug>/
    if not is_system_admin(user) and not is_super_admin(user):
        redir = _redirect_to_org_home(user)
        if redir is not None:
            return redir
    organizations = get_accessible_organizations(user)
    organization_count = len(organizations)

    active_org_id = request.session.get('active_org_id')
    active_organization = None

    if active_org_id:
        for org in organizations:
            if str(org.id) == str(active_org_id):
                active_organization = org
                break
        else:
            # Clear invalid organization selection
            request.session.pop('active_org_id', None)

    # Auto-select organization for non system/super admins when only one available
    if not is_system_admin(user) and not is_super_admin(user) and organization_count == 1 and active_organization is None:
        active_organization = organizations[0]
        request.session['active_org_id'] = str(active_organization.id)

    has_organizations = organization_count > 0
    # Show selection modal for system/super admins when they have multiple orgs
    show_org_selection_modal = (is_system_admin(user) or is_super_admin(user)) and has_organizations and active_organization is None

    context = {
        'organization_options': organizations,
        'active_organization': active_organization,
        'has_organizations': has_organizations,
        'show_org_selection_modal': show_org_selection_modal,
        'is_super_admin': is_super_admin(user),
        'is_system_admin': is_system_admin(user),
    }

    if active_organization:
        departments_qs = Department.objects.filter(
            organization=active_organization,
            is_active=True
        ).select_related('parent_department')

        memberships_qs = OrganizationMembership.objects.filter(
            organization=active_organization,
            is_active=True
        ).select_related('user', 'user__profile')

        context.update({
            'department_count': departments_qs.count(),
            'admin_department_count': departments_qs.filter(is_administrative=True).count(),
            'recent_departments': departments_qs.order_by('-created_at')[:5],
            'membership_counts': get_membership_counts(active_organization, include_org_creator=True),
            'recent_memberships': memberships_qs.order_by('-joined_at')[:5],
            'fiscal_year': active_organization.get_current_fiscal_year(),
        })

    return render(request, 'organizations/superuser/organization_dashboard.html', context)


@login_required
def select_active_organization(request):
    """Set the active organization for the current session"""
    if request.method == 'POST':
        org_id = request.POST.get('organization_id')
        next_url = request.POST.get('next') or reverse('home')

        available_organizations = get_accessible_organizations(request.user)
        for organization in available_organizations:
            if str(organization.id) == str(org_id):
                request.session['active_org_id'] = str(organization.id)
                messages.success(request, f'Switched to organization "{organization.name}".')
                break
        else:
            messages.error(request, "You don't have access to the selected organization.")

        return redirect(next_url)

    return redirect('home')


def _redirect_to_org_home(user):
    """Redirect single-org user to their organization's home URL (/org/<slug>/)."""
    orgs = get_accessible_organizations(user)
    if len(orgs) != 1:
        return None
    org = orgs[0]
    if not org.slug:
        org.save()  # Populates slug from name if blank
    return redirect('org_home', slug=org.slug)


@login_required
def organization_home_by_slug(request, slug):
    """
    Organization dashboard at /org/<slug>/. One URL per organization (e.g. /org/gifted-hands/).
    User must be a member of this organization; otherwise 403 or redirect. Prevents URL tampering.
    """
    user = request.user
    organization = get_object_or_404(Organization, slug=slug, is_active=True)
    accessible = get_accessible_organizations(user)
    if organization not in accessible:
        if is_system_admin(user) or is_super_admin(user):
            return redirect('home')
        if len(accessible) == 1:
            other = accessible[0]
            if not other.slug:
                other.save()
            return redirect('org_home', slug=other.slug)
        if len(accessible) > 1:
            return redirect('organizations:list')
        messages.error(request, "You do not have access to this organization.")
        return redirect('home')

    # Get user's role in this organization
    try:
        membership = OrganizationMembership.objects.get(
            user=user,
            organization=organization,
            is_active=True
        )
        user_role = membership.role
    except OrganizationMembership.DoesNotExist:
        user_role = None

    # Counts and summary data
    department_count = Department.objects.filter(
        organization=organization,
        is_active=True
    ).count()
    members_count = OrganizationMembership.objects.filter(
        organization=organization,
        is_active=True
    ).count()
    fiscal_year = organization.get_current_fiscal_year()
    recent_departments = Department.objects.filter(
        organization=organization,
        is_active=True
    ).select_related('parent_department').order_by('-created_at')[:5]
    recent_members = OrganizationMembership.objects.filter(
        organization=organization,
        is_active=True
    ).select_related('user', 'user__profile').order_by('-joined_at')[:5]

    # Staff view: same structure as superuser dashboard but no ORG_CREATOR
    membership_counts = get_membership_counts(organization, include_org_creator=False)

    context = {
        'organization': organization,
        'user_role': user_role,
        'department_count': department_count,
        'members_count': members_count,
        'membership_counts': membership_counts,
        'fiscal_year': fiscal_year,
        'recent_departments': recent_departments,
        'recent_members': recent_members,
    }
    return render(request, 'organizations/staff/organization_home.html', context)


@login_required
def redirect_to_org_home(request):
    """
    Legacy: /dashboard/ or /organizations/my-organization/ redirect to /org/<slug>/
    for single-org users; others to home or list.
    """
    user = request.user
    if is_system_admin(user) or is_super_admin(user):
        return redirect('home')
    redir = _redirect_to_org_home(user)
    if redir is not None:
        return redir
    orgs = get_accessible_organizations(user)
    if len(orgs) == 0:
        messages.info(request, "You are not a member of any organization yet.")
        return redirect('home')
    return redirect('organizations:list')


@login_required
def organization_list(request):
    """List all organizations accessible to the user"""
    user = request.user

    # Staff with exactly one org go straight to their org home at /org/<slug>/
    if not is_system_admin(user) and not is_super_admin(user):
        redir = _redirect_to_org_home(user)
        if redir is not None:
            return redir

    if is_system_admin(user):
        # System admins can see all organizations
        organizations = Organization.objects.all().select_related('organization_type', 'created_by').order_by('name')
    elif is_super_admin(user):
        # Super admins see only organizations they created or are members of
        organizations = get_accessible_organizations(user)
    else:
        # Regular users see only organizations they're members of
        memberships = OrganizationMembership.objects.filter(
            user=user,
            is_active=True
        ).select_related('organization', 'organization__organization_type')
        organizations = [membership.organization for membership in memberships]
        # Convert to queryset for consistent filtering
        org_ids = [org.id for org in organizations]
        organizations = Organization.objects.filter(id__in=org_ids).select_related('organization_type', 'created_by').order_by('name')
    
    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        organizations = organizations.filter(
            Q(name__icontains=search_query) |
            Q(registration_number__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(city__icontains=search_query) |
            Q(country__icontains=search_query)
        )
    
    # Filter by organization type
    org_type_filter = request.GET.get('organization_type', '')
    if org_type_filter:
        organizations = organizations.filter(organization_type_id=org_type_filter)
    
    # Filter by status
    status_filter = request.GET.get('status', '')
    if status_filter == 'active':
        organizations = organizations.filter(is_active=True)
    elif status_filter == 'inactive':
        organizations = organizations.filter(is_active=False)
    
    # Filter by country (country is stored as country code in DB, e.g., 'US', 'NG')
    # But some old data might have country names, so we check both
    country_filter = request.GET.get('country', '')
    if country_filter:
        # Get country name from code for backward compatibility
        country_name = dict(countries).get(country_filter, '')
        # Filter by code (preferred) or name (for backward compatibility)
        if country_name:
            organizations = organizations.filter(
                Q(country=country_filter) | Q(country=country_name)
            )
        else:
            organizations = organizations.filter(country=country_filter)
    
    # Filter by currency
    currency_filter = request.GET.get('currency', '')
    if currency_filter:
        organizations = organizations.filter(default_currency=currency_filter)
    
    # Filter by email domain (has/doesn't have)
    email_domain_filter = request.GET.get('email_domain', '')
    if email_domain_filter == 'has':
        organizations = organizations.exclude(email_domain__isnull=True).exclude(email_domain='')
    elif email_domain_filter == 'none':
        organizations = organizations.filter(Q(email_domain__isnull=True) | Q(email_domain=''))
    
    # Get countries from django-countries (all available countries)
    # Convert to list of tuples: [(code, name), ...]
    country_choices = [(code, name) for code, name in countries]
    
    # Get currencies from constants (all available currencies in the system)
    # Format: just show currency code (e.g., "NGN" instead of "NGN - Nigerian Naira")
    # Sort alphabetically by currency code
    currency_choices = sorted([(code, code) for code, _ in CURRENCY_CHOICES])
    
    # Pagination
    paginator = Paginator(organizations, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get organization types for filter
    organization_types = OrganizationType.objects.filter(is_active=True)
    
    context = {
        'organizations': page_obj,
        'organization_types': organization_types,
        'country_choices': country_choices,
        'currency_choices': currency_choices,
        'search_query': search_query,
        'org_type_filter': org_type_filter,
        'status_filter': status_filter,
        'country_filter': country_filter,
        'currency_filter': currency_filter,
        'email_domain_filter': email_domain_filter,
        'is_super_admin': is_super_admin(user),
    }
    
    return render(request, 'organizations/superuser/organization_list.html', context)


@login_required
def organization_detail(request, org_id):
    """View organization details"""
    organization = get_object_or_404(Organization, id=org_id)
    user = request.user
    
    # Check access
    if not is_system_admin(user) and not is_super_admin(user):
        try:
            membership = OrganizationMembership.objects.get(
                user=user,
                organization=organization,
                is_active=True
            )
        except OrganizationMembership.DoesNotExist:
            messages.error(request, "You don't have access to this organization.")
            return redirect('organizations:list')
    elif is_super_admin(user):
        # Super admin must have created it or be a member
        if organization.created_by != user:
            try:
                OrganizationMembership.objects.get(
                    user=user,
                    organization=organization,
                    is_active=True
                )
            except OrganizationMembership.DoesNotExist:
                messages.error(request, "You don't have access to this organization.")
                return redirect('organizations:list')
    
    # Get user's role in this organization
    user_role = None
    if not is_system_admin(user) and not is_super_admin(user):
        try:
            membership = OrganizationMembership.objects.get(
                user=user,
                organization=organization,
                is_active=True
            )
            user_role = membership.role
        except OrganizationMembership.DoesNotExist:
            pass
    
    # Get organization members
    members = OrganizationMembership.objects.filter(
        organization=organization,
        is_active=True
    ).select_related('user', 'user__profile')
    
    # Get departments - separate parent departments from sub-departments
    all_departments = Department.objects.filter(
        organization=organization,
        is_active=True
    ).select_related('parent_department').order_by('name')
    
    # Filter parent departments (no parent) and sub-departments (have parent)
    parent_departments = [dept for dept in all_departments if dept.parent_department is None]
    sub_departments = [dept for dept in all_departments if dept.parent_department is not None]
    
    # Group sub-departments by parent department
    sub_departments_by_parent = {}
    for sub_dept in sub_departments:
        parent_id = str(sub_dept.parent_department.id)
        if parent_id not in sub_departments_by_parent:
            sub_departments_by_parent[parent_id] = {
                'parent': sub_dept.parent_department,
                'sub_departments': []
            }
        sub_departments_by_parent[parent_id]['sub_departments'].append(sub_dept)
    
    # Get current fiscal year
    fiscal_year = organization.get_current_fiscal_year()
    
    context = {
        'organization': organization,
        'user_role': user_role,
        'can_manage': can_manage_organization(user, organization),
        'is_super_admin': is_super_admin(user),
        'members': members,
        'departments': parent_departments,  # Keep for backward compatibility
        'parent_departments': parent_departments,
        'sub_departments': sub_departments,
        'sub_departments_by_parent': sub_departments_by_parent,
        'fiscal_year': fiscal_year,
    }
    
    return render(request, 'organizations/superuser/organization_detail.html', context)


@login_required
def organization_create_type_selection(request):
    """Step 1: Select organization type"""
    if request.method == 'POST':
        form = OrganizationTypeSelectionForm(request.POST)
        if form.is_valid():
            organization_type = form.cleaned_data['organization_type']
            return redirect('organizations:create', org_type_id=organization_type.id)
    else:
        form = OrganizationTypeSelectionForm()
    
    organization_types = OrganizationType.objects.filter(is_active=True)
    
    context = {
        'form': form,
        'organization_types': organization_types,
    }
    
    return render(request, 'organizations/superuser/organization_create_type_selection.html', context)


@login_required
def organization_create(request, org_type_id):
    """Step 2: Create organization with selected type"""
    organization_type = get_object_or_404(OrganizationType, id=org_type_id, is_active=True)
    user = request.user
    default_departments = organization_type.default_departments or []
    initial_departments = default_departments.copy()

    # Only super admins or authenticated users can create organizations
    # (Regular users can create organizations, they become org admins)

    if request.method == 'POST':
        custom_departments_payload = request.POST.get('custom_departments', '').strip()
        if custom_departments_payload:
            try:
                parsed_departments = json.loads(custom_departments_payload)
                if isinstance(parsed_departments, list):
                    initial_departments = [
                        dept.strip() for dept in parsed_departments if isinstance(dept, str)
                    ]
                else:
                    initial_departments = default_departments.copy()
            except json.JSONDecodeError:
                initial_departments = default_departments.copy()

        form = OrganizationCreateForm(request.POST, organization_type=organization_type)
        if form.is_valid():
            organization = None
            try:
                # Extract form data
                cleaned_data = form.cleaned_data
                metadata = cleaned_data.get('metadata', {}) or {}

                departments_override = None
                custom_departments_raw = request.POST.get('custom_departments', '').strip()
                if custom_departments_raw:
                    try:
                        departments_list = json.loads(custom_departments_raw)
                        if isinstance(departments_list, list) and departments_list:
                            first = departments_list[0]
                            if isinstance(first, dict):
                                departments_override = []
                                for d in departments_list:
                                    if not isinstance(d, dict):
                                        continue
                                    name = (d.get('name') or d.get('code') or '').strip()
                                    if not name:
                                        continue
                                    departments_override.append({
                                        'name': name,
                                        'code': (d.get('code') or '').strip(),
                                        'description': (d.get('description') or '').strip(),
                                        'is_administrative': bool(d.get('is_administrative')),
                                    })
                            else:
                                departments_override = [
                                    dept.strip() for dept in departments_list
                                    if isinstance(dept, str) and dept.strip()
                                ]
                    except json.JSONDecodeError:
                        departments_override = None

                if departments_override is not None:
                    metadata['custom_departments'] = departments_override

                # Create or get user from organization email
                org_email = cleaned_data['email']
                org_user = None
                org_user_created = False
                
                # Validate organization email domain if email_domain is set
                # Note: During creation, email_domain might be auto-detected, so we validate after org creation
                
                try:
                    org_user = User.objects.get(email=org_email)
                except User.DoesNotExist:
                    org_user_created = True
                    # Create a new user for the organization email
                    username = org_email.split('@')[0]  # Use email prefix as username
                    # Ensure username is unique
                    base_username = username
                    counter = 1
                    while User.objects.filter(username=username).exists():
                        username = f"{base_username}{counter}"
                        counter += 1
                    
                    # Create user with a temporary password (they'll reset via invitation)
                    from django.contrib.auth.hashers import make_password
                    import secrets
                    temp_password = secrets.token_urlsafe(32)  # Generate secure random password
                    org_user = User.objects.create_user(
                        username=username,
                        email=org_email,
                        password=temp_password,
                        is_active=False  # Inactive until they set password via invitation
                    )
                    # UserProfile is auto-created via signal

                # Create organization using utility function
                organization, departments = create_organization_with_defaults(
                    organization_type_code=organization_type.code,
                    name=cleaned_data['name'],
                    registration_number=cleaned_data['registration_number'],
                    email=cleaned_data['email'],
                    phone=cleaned_data['phone'],
                    address=cleaned_data['address'],
                    city=cleaned_data['city'],
                    state_province=cleaned_data.get('state_province', ''),
                    country=cleaned_data['country'],
                    postal_code=cleaned_data['postal_code'],
                    created_by=user,
                    metadata=metadata,
                    fiscal_year_start=cleaned_data['fiscal_year_start'],
                    fiscal_year_end=cleaned_data['fiscal_year_end'],
                    default_currency=cleaned_data.get('default_currency', 'USD'),
                    timezone_name=cleaned_data.get('timezone', 'America/New_York'),
                    departments_override=departments_override,
                    email_domain=cleaned_data.get('email_domain'),
                )
                
                # Update email_format_pattern if provided
                if cleaned_data.get('email_format_pattern'):
                    organization.email_format_pattern = cleaned_data['email_format_pattern']
                    organization.save()
                
                # Validate org_user email against organization domain (after org is created)
                if organization.email_domain:
                    from .email_validation import validate_organization_email
                    try:
                        validate_organization_email(org_email, organization)
                    except Exception as e:
                        # Log warning but don't block organization creation
                        # The org admin email might be different from staff domain
                        messages.warning(request, f"Note: Organization admin email '{org_email}' may not match staff email domain '{organization.email_domain}'. Staff emails will be validated against the domain.")

                # Ensure org_user has a profile
                if not hasattr(org_user, 'profile'):
                    UserProfile.objects.create(user=org_user)

                # Determine roles: If creator is super admin, they get ORG_CREATOR; org_user gets ORG_ADMIN
                # If creator and org_user are the same, check if creator is super admin
                if user == org_user:
                    # Same user - check if they're super admin
                    org_user_role = 'ORG_CREATOR' if is_super_admin(user) else 'ORG_ADMIN'
                    membership, created = OrganizationMembership.objects.get_or_create(
                        user=org_user,
                        organization=organization,
                        defaults={
                            'role': org_user_role,
                            'is_active': True,
                            'invited_by': user
                        }
                    )
                    if not created:
                        # Update existing membership role if creator is super admin
                        if is_super_admin(user) and membership.role != 'ORG_CREATOR':
                            membership.role = 'ORG_CREATOR'
                        elif not is_super_admin(user) and membership.role != 'ORG_ADMIN':
                            membership.role = 'ORG_ADMIN'
                        membership.is_active = True
                        membership.save()
                else:
                    # Different users - org_user gets ORG_ADMIN, creator gets ORG_CREATOR if super admin
                    # Create membership for org_user (the email owner)
                    membership, created = OrganizationMembership.objects.get_or_create(
                        user=org_user,
                        organization=organization,
                        defaults={
                            'role': 'ORG_ADMIN',
                            'is_active': True,
                            'invited_by': user
                        }
                    )
                    if not created:
                        membership.role = 'ORG_ADMIN'
                        membership.is_active = True
                        membership.save()
                    
                    # Create membership for creator (if super admin, use ORG_CREATOR)
                    creator_role = 'ORG_CREATOR' if is_super_admin(user) else 'ORG_ADMIN'
                    creator_membership, created = OrganizationMembership.objects.get_or_create(
                        user=user,
                        organization=organization,
                        defaults={
                            'role': creator_role,
                            'is_active': True,
                            'invited_by': user
                        }
                    )
                    if not created:
                        # Update existing membership role if creator is super admin
                        if is_super_admin(user) and creator_membership.role != 'ORG_CREATOR':
                            creator_membership.role = 'ORG_CREATOR'
                        creator_membership.is_active = True
                        creator_membership.save()
                    
                    # Set creator's primary organization if they don't have one
                    if not user.profile.primary_organization:
                        user.profile.primary_organization = organization
                        user.profile.save()

                # Update org_user's profile role if they're not already an admin
                if org_user.profile.role not in ['SUPER_ADMIN', 'ORG_ADMIN']:
                    org_user.profile.role = 'ORG_ADMIN'
                    org_user.profile.save()

                # Set org_user's primary organization if they don't have one
                if not org_user.profile.primary_organization:
                    org_user.profile.primary_organization = organization
                    org_user.profile.save()

                # If we created a new user for the contact email, send verification link so they can set password and sign in
                if org_user_created:
                    verification = AccountVerificationToken.objects.create(user=org_user)
                    verify_url = verification.get_verify_url(request)
                    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@budgetv3.com')
                    try:
                        send_mail(
                            subject=f'Verify your account – {organization.name}',
                            message=f'''Your organization "{organization.name}" has been set up in Budget System V3.

Use the link below to verify your email and set your password. You will then be able to sign in as the organization administrator.

{verify_url}

This link expires in 7 days.

If you did not request this, please ignore this email.
''',
                            from_email=from_email,
                            recipient_list=[org_email],
                            fail_silently=False,
                        )
                        messages.success(
                            request,
                            f'Organization "{organization.name}" created successfully. A verification link was sent to {org_email} so they can set their password and sign in.'
                        )
                    except Exception as email_err:
                        messages.warning(
                            request,
                            f'Organization "{organization.name}" created, but the verification email to {org_email} could not be sent: {email_err}. They can contact support for a new link.'
                        )
                else:
                    messages.success(
                        request,
                        f'Organization "{organization.name}" created successfully! '
                        f'{len(departments)} departments were created automatically.'
                    )
                return redirect('organizations:detail', org_id=organization.id)

            except Exception as e:
                if organization is not None:
                    try:
                        organization.delete()
                    except Exception:
                        pass
                messages.error(request, f'Error creating organization: {str(e)}')
    else:
        form = OrganizationCreateForm(organization_type=organization_type)

    context = {
        'form': form,
        'organization_type': organization_type,
        'required_fields': organization_type.required_fields or [],
        'default_departments': default_departments,
        'initial_departments': initial_departments,
    }

    return render(request, 'organizations/superuser/organization_create.html', context)


@login_required
def organization_update(request, org_id):
    """Update an existing organization"""
    organization = get_object_or_404(Organization, id=org_id)
    user = request.user
    
    # Check permissions
    if not can_manage_organization(user, organization):
        messages.error(request, "You don't have permission to edit this organization.")
        return redirect('organizations:detail', org_id=org_id)
    
    if request.method == 'POST':
        form = OrganizationUpdateForm(
            request.POST,
            instance=organization,
            organization_type=organization.organization_type
        )
        if form.is_valid():
            organization = form.save()
            messages.success(request, f'Organization "{organization.name}" updated successfully!')
            return redirect('organizations:detail', org_id=organization.id)
    else:
        form = OrganizationUpdateForm(
            instance=organization,
            organization_type=organization.organization_type
        )
    
    context = {
        'form': form,
        'organization': organization,
        'organization_type': organization.organization_type,
        'required_fields': organization.organization_type.required_fields or [],
    }
    
    return render(request, 'organizations/superuser/organization_update.html', context)


@login_required
def organization_delete(request, org_id):
    """Delete an organization (soft delete by setting is_active=False)"""
    organization = get_object_or_404(Organization, id=org_id)
    user = request.user
    
    # Only system admins can delete organizations
    if not is_system_admin(user):
        messages.error(request, "You don't have permission to delete organizations.")
        return redirect('organizations:detail', org_id=org_id)
    
    if request.method == 'POST':
        organization_name = organization.name
        organization.is_active = False
        organization.save()
        messages.success(request, f'Organization "{organization_name}" has been deactivated.')
        return redirect('organizations:list')
    
    context = {
        'organization': organization,
    }
    
    return render(request, 'organizations/superuser/organization_delete.html', context)


@login_required
def get_organization_type_info(request, org_type_id):
    """API endpoint to get organization type information (for AJAX)"""
    organization_type = get_object_or_404(OrganizationType, id=org_type_id, is_active=True)
    
    data = {
        'id': organization_type.id,
        'name': organization_type.name,
        'code': organization_type.code,
        'description': organization_type.description,
        'default_departments': organization_type.default_departments,
        'default_budget_categories': organization_type.default_budget_categories,
        'required_fields': organization_type.required_fields,
        'fiscal_year_template': organization_type.fiscal_year_template,
    }
    
    return JsonResponse(data)


def get_states_for_country(request):
    """API endpoint to get states/provinces for a given country code (for AJAX)"""
    from django.views.decorators.http import require_http_methods
    from django.views.decorators.csrf import csrf_exempt
    
    country_code = request.GET.get('country_code', '').upper().strip()
    
    if not country_code:
        return JsonResponse({'error': 'Country code is required', 'states': []}, status=400)
    
    try:
        states = get_states_for_country_json(country_code)
        
        return JsonResponse({
            'states': states,
            'country_code': country_code,
            'count': len(states)
        })
    except Exception as e:
        return JsonResponse({
            'error': str(e),
            'states': [],
            'country_code': country_code
        }, status=500)
