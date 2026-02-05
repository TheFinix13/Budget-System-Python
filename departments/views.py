from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render, get_object_or_404
from django.db.models import Q, Count

from accounts.models import UserProfile, OrganizationMembership
from organizations.models import Organization
from organizations.views import is_system_admin, is_super_admin, get_accessible_organizations
from .forms import DepartmentForm
from .models import Department


def user_is_system_admin(user):
    if not user.is_authenticated:
        return False
    try:
        return user.profile.role == 'SYSTEM_ADMIN'
    except UserProfile.DoesNotExist:
        return False


def user_is_super_admin(user):
    if not user.is_authenticated:
        return False
    try:
        return user.profile.role == 'SUPER_ADMIN'
    except UserProfile.DoesNotExist:
        return False


def get_user_organizations(user):
    """Get organizations accessible to the user"""
    # Use the same logic as organizations app
    return get_accessible_organizations(user)


def _get_descendant_ids(department):
    """Return list of ids of all descendants (direct and nested)."""
    ids = []
    stack = list(department.sub_departments.values_list('id', flat=True))
    while stack:
        curr = stack.pop()
        ids.append(curr)
        stack.extend(
            Department.objects.filter(parent_department_id=curr).values_list('id', flat=True)
        )
    return ids


def _cascade_parent_code_to_sub_departments(department, old_code, new_code):
    """
    When a parent department's code changes, update all sub-department codes
    that use the old prefix (e.g. LABORATORY_SUG -> LIB_SUG when LABORATORY -> LIB).
    Returns the number of sub-departments updated.
    """
    old_code = (old_code or '').strip().upper()
    new_code = (new_code or '').strip().upper()
    if not old_code or not new_code or old_code == new_code:
        return 0
    descendant_ids = _get_descendant_ids(department)
    if not descendant_ids:
        return 0
    updated = 0
    org = department.organization
    for d in Department.objects.filter(id__in=descendant_ids):
        c = (d.code or '').strip().upper()
        if c == old_code:
            new_c = new_code
        elif c.startswith(old_code + '_'):
            new_c = new_code + c[len(old_code):]
        else:
            continue
        base = new_c
        suffix = 1
        while Department.objects.filter(organization=org, code=new_c).exclude(pk=d.pk).exists():
            new_c = f"{base}_{suffix}"[:50]
            suffix += 1
        d.code = new_c
        d.save(update_fields=['code'])
        updated += 1
    return updated


@login_required
def department_list(request):
    user = request.user
    organizations = get_user_organizations(user)
    organization_count = len(organizations)

    active_org_id = request.session.get('active_org_id')
    active_organization = None

    if active_org_id:
        for org in organizations:
            if str(org.id) == str(active_org_id):
                active_organization = org
                break
        else:
            request.session.pop('active_org_id', None)

    if not is_system_admin(user) and not user_is_super_admin(user) and organization_count == 1 and active_organization is None:
        active_organization = organizations[0]
        request.session['active_org_id'] = str(active_organization.id)

    has_organizations = organization_count > 0
    show_selection_modal = (is_system_admin(user) or user_is_super_admin(user)) and has_organizations and active_organization is None

    context = {
        'active_organization': active_organization,
        'organization_options': organizations,
        'has_organizations': has_organizations,
        'show_org_selection_modal': show_selection_modal,
    }

    if active_organization:
        # Get all departments for the organization (before filtering)
        all_departments = Department.objects.filter(
            organization=active_organization,
            is_active=True
        ).select_related('parent_department', 'organization').prefetch_related('sub_departments').order_by('name')
        
        # Get parent departments (for dropdown) - these are departments with no parent
        parent_departments = all_departments.filter(parent_department__isnull=True).order_by('name')
        
        # Start with all departments for filtering
        departments = all_departments

        # Search functionality
        search_query = request.GET.get('search', '')
        if search_query:
            departments = departments.filter(
                Q(name__icontains=search_query) |
                Q(code__icontains=search_query) |
                Q(description__icontains=search_query)
            )
        
        # Filter by administrative status
        admin_filter = request.GET.get('administrative', '')
        if admin_filter == 'true':
            departments = departments.filter(is_administrative=True)
        elif admin_filter == 'false':
            departments = departments.filter(is_administrative=False)
        
        # Filter by parent department
        parent_filter = request.GET.get('parent', '')
        if parent_filter == 'none':
            # Show only departments with no parent (parent departments)
            departments = departments.filter(parent_department__isnull=True)
        elif parent_filter and parent_filter != 'all':
            # Show only sub-departments of the selected parent
            departments = departments.filter(parent_department_id=parent_filter)
        
        # Filter by has sub-departments
        has_subdept_filter = request.GET.get('has_subdepartments', '')
        if has_subdept_filter == 'true':
            # Only show departments that have sub-departments
            departments = departments.annotate(
                sub_dept_count=Count('sub_departments', filter=Q(sub_departments__is_active=True))
            ).filter(sub_dept_count__gt=0)
        elif has_subdept_filter == 'false':
            # Only show departments with no sub-departments
            departments = departments.annotate(
                sub_dept_count=Count('sub_departments', filter=Q(sub_departments__is_active=True))
            ).filter(sub_dept_count=0)

        context.update({
            'departments': departments,
            'parent_departments': parent_departments,  # For dropdown
            'department_count': departments.count(),
            'search_query': search_query,
            'administrative_filter': admin_filter,
            'parent_filter': parent_filter,
            'has_subdept_filter': has_subdept_filter,
            'is_super_admin': user_is_super_admin(user),
            'is_system_admin': is_system_admin(user),
        })
    elif not has_organizations:
        messages.info(
            request,
            "You do not have any organizations yet. Create an organization to manage departments."
        )

    # Single-org staff: use staff template (base_org) and pass organization + user_role
    use_staff_template = (
        organization_count == 1
        and not is_system_admin(user)
        and not user_is_super_admin(user)
        and active_organization is not None
    )
    if use_staff_template:
        context['organization'] = active_organization
        try:
            membership = OrganizationMembership.objects.get(
                user=user,
                organization=active_organization,
                is_active=True
            )
            context['user_role'] = membership.role
        except OrganizationMembership.DoesNotExist:
            context['user_role'] = None
        return render(request, 'departments/staff/department_list.html', context)

    return render(request, 'departments/superuser/department_list.html', context)


@login_required
def department_create(request):
    # 1. Check for Active Organization
    active_org_id = request.session.get('active_org_id')
    if not active_org_id:
        messages.error(request, "Please select an organization first.")
        return redirect('departments:list')

    active_organization = Organization.objects.filter(id=active_org_id).first()
    if not active_organization:
        messages.error(request, "Invalid organization.")
        return redirect('departments:list')

    # Permission check
    user_profile = getattr(request.user, 'profile', None)
    if not is_system_admin(request.user) and not user_is_super_admin(request.user):
        # Check if user is ORG_ADMIN or ORG_CREATOR for this organization
        try:
            membership = OrganizationMembership.objects.get(
                user=request.user,
                organization=active_organization,
                is_active=True
            )
            if membership.role not in ['ORG_ADMIN', 'ORG_CREATOR']:
                messages.error(request, "You do not have permission to create departments.")
                return redirect('departments:list')
        except OrganizationMembership.DoesNotExist:
            messages.error(request, "You do not have permission to create departments.")
            return redirect('departments:list')

    if request.method == 'POST':
        form = DepartmentForm(request.POST, organization=active_organization)
        if form.is_valid():
            department = form.save(commit=False)
            department.organization = active_organization
            department.created_by = request.user

            # Use code from POST (split field sends combined parent + user input)
            submitted_code = request.POST.get('code', '').strip().upper()
            parent_dept = department.parent_department
            parent_code = None
            if parent_dept:
                parent_dept.refresh_from_db()
                parent_code = (parent_dept.code or '').strip().upper() or None

            if submitted_code:
                if parent_code and not (submitted_code.startswith(parent_code + '_') or submitted_code == parent_code):
                    submitted_code = f"{parent_code}_{submitted_code}"
                department.code = submitted_code
            elif parent_code:
                department.code = parent_code
            elif not department.code:
                # Auto-generate when no code provided
                if parent_code:
                    base_name = department.name.upper().replace(' ', '_').replace('&', '').replace('/', '_')[:20]
                    department.code = f"{parent_code}_{base_name}"
                else:
                    department.code = department.name.upper().replace(' ', '_').replace('&', '').replace('/', '_')[:45]

            # Ensure code is unique
            if department.code:
                base_code = department.code
                suffix = 1
                while Department.objects.filter(organization=active_organization, code=department.code).exists():
                    department.code = f"{base_code}_{suffix}"[:50]
                    suffix += 1

            department.save()
            messages.success(request, f"Department '{department.name}' created successfully.")
            return redirect('departments:list')
    else:
        form = DepartmentForm(organization=active_organization)

    # Department data for parent code prefix (same org, all active departments)
    import json
    departments = Department.objects.filter(
        organization=active_organization,
        is_active=True
    ).select_related('parent_department')
    department_data = [{'id': str(d.id), 'name': d.name, 'code': d.code or ''} for d in departments]

    user_code_input = ''
    current_parent_id = ''
    if request.method == 'POST':
        current_parent_id = request.POST.get('parent_department', '') or ''
        raw_code = request.POST.get('code', '').strip().upper()
        if current_parent_id and raw_code:
            parent_dept = next((d for d in departments if str(d.id) == current_parent_id), None)
            if parent_dept and parent_dept.code:
                pc = parent_dept.code.strip().upper()
                if raw_code.startswith(pc + '_'):
                    user_code_input = raw_code[len(pc) + 1:]
                elif raw_code != pc:
                    user_code_input = raw_code
        elif raw_code:
            user_code_input = raw_code

    return render(request, 'departments/superuser/department_create.html', {
        'form': form,
        'active_organization': active_organization,
        'department_data': json.dumps(department_data),
        'user_code_input': user_code_input,
        'current_parent_id': current_parent_id,
    })


@login_required
def department_detail(request, dept_id):
    """
    View to display the details of a single department.
    Handles the check for the department's organization membership.
    """
    # 1. Fetch the Department object or raise 404
    department = get_object_or_404(
        Department.objects.select_related('organization', 'parent_department'),
        id=dept_id,
        is_active=True
    )

    # 2. Check if the department belongs to the user's active organization (optional but good practice)
    active_org_id = request.session.get('active_org_id')

    if not active_org_id or str(department.organization.id) != active_org_id:
        messages.error(request, "Access denied. The department does not belong to your active organization.")
        return redirect('departments:list')

    # Note: Full permission checks (read access) can be added here if needed.

    # Get department members through OrganizationMembership
    from accounts.models import OrganizationMembership
    department_members = OrganizationMembership.objects.filter(
        organization=department.organization,
        departments=department,
        is_active=True
    ).select_related('user').order_by('user__first_name', 'user__last_name', 'user__email')
    
    # Get sub-departments (only if this is a parent department)
    sub_departments = department.sub_departments.filter(is_active=True).order_by('name')
    is_parent_department = sub_departments.exists()

    context = {
        'department': department,
        'active_organization': department.organization,
        'sub_departments': sub_departments,
        'is_parent_department': is_parent_department,
        'department_members': department_members,
    }

    # 3. Render the detail template
    return render(request, 'departments/superuser/department_detail.html', context)

@login_required
def department_update(request, dept_id):
    # 1. Fetch the object to be updated
    department = get_object_or_404(Department, id=dept_id)
    user = request.user

    # --- THE AUTHORIZATION CHECK ---
    # Check if user is system admin, super admin, or org admin/creator for this organization
    is_authorized = is_system_admin(user) or user_is_super_admin(user)
    
    if not is_authorized:
        # Check if user is org admin or org creator for this organization
        try:
            membership = OrganizationMembership.objects.get(
                user=user,
                organization=department.organization,
                is_active=True
            )
            # ORG_CREATOR has the same privileges as ORG_ADMIN
            is_authorized = membership.role in ['ORG_ADMIN', 'ORG_CREATOR']
        except OrganizationMembership.DoesNotExist:
            is_authorized = False

    # is_authorized = is_super_admin or \
    #                 department.organization.is_user_admin(user)

    if not is_authorized:
        # User lacks permission, redirect to department detail or list
        messages.error(request, "You don't have permission to edit this department.")
        return redirect('departments:detail', dept_id=department.id)

    if request.method == 'POST':
        # Store old code before any updates (for cascade to sub-departments)
        old_code = (department.code or '').strip().upper()

        form = DepartmentForm(request.POST, instance=department, organization=department.organization, exclude_department=department)
        if form.is_valid():
            updated_department = form.save(commit=False)
            
            submitted_code = request.POST.get('code', '').strip().upper()
            parent_dept = updated_department.parent_department
            parent_code = None
            if parent_dept:
                parent_dept.refresh_from_db()
                parent_code = parent_dept.code or ''
                if parent_code:
                    parent_code = parent_code.strip().upper()
            
            if submitted_code:
                if parent_code:
                    if submitted_code.startswith(parent_code + '_'):
                        final_code = submitted_code
                    elif submitted_code == parent_code:
                        final_code = submitted_code
                    else:
                        final_code = f"{parent_code}_{submitted_code}"
                else:
                    final_code = submitted_code
                updated_department.code = final_code
            elif parent_code:
                updated_department.code = parent_code
            else:
                base_name = updated_department.name.upper().replace(' ', '_').replace('&', '').replace('/', '_')[:45]
                updated_department.code = base_name
            
            if updated_department.code:
                base_code = updated_department.code
                suffix = 1
                while Department.objects.filter(organization=updated_department.organization, code=updated_department.code).exclude(pk=updated_department.pk).exists():
                    updated_department.code = f"{base_code}_{suffix}"[:50]
                    suffix += 1
            
            updated_department.save()
            new_code = (updated_department.code or '').strip().upper()
            cascade_count = _cascade_parent_code_to_sub_departments(department, old_code, new_code)

            if cascade_count:
                messages.success(
                    request,
                    f'Department "{updated_department.name}" updated successfully! '
                    f'{cascade_count} sub-department(s) had their codes updated to match the new parent code.'
                )
            else:
                messages.success(request, f'Department "{updated_department.name}" updated successfully!')
            return redirect('departments:detail', dept_id=department.id)
        else:
            # Form validation errors
            messages.error(request, 'Please correct the errors below and try again.')
    else:
        # 4. Display the pre-filled form
        form = DepartmentForm(instance=department, organization=department.organization, exclude_department=department)

    # Prepare department data for JavaScript (for parent code lookup)
    import json
    departments = Department.objects.filter(
        organization=department.organization,
        is_active=True
    ).exclude(pk=department.pk).select_related('parent_department')
    
    department_data = [
        {
            'id': str(dept.id),
            'name': dept.name,
            'code': dept.code or '',
        }
        for dept in departments
    ]

    # Split current code if it has a parent prefix for display
    current_code = department.code or ''
    user_code_input = current_code
    if department.parent_department and department.parent_department.code:
        parent_code = department.parent_department.code
        if current_code.startswith(parent_code + '_'):
            # Extract user input part (after parent_code_)
            user_code_input = current_code[len(parent_code) + 1:]
        elif current_code == parent_code:
            # Code is just the parent code, no user input
            user_code_input = ''
        elif not current_code.startswith(parent_code):
            # Code doesn't match parent - might be old format, keep as-is
            user_code_input = current_code
    # If no parent, user_code_input is the full code
    
    # Store user input for template (we'll use a custom field, not form field)
    context_user_code = user_code_input

    has_sub_departments = department.sub_departments.filter(is_active=True).exists()

    context = {
        'form': form,
        'department': department,
        'organization': department.organization,
        'page_title': f'Edit {department.name}',
        'department_data': json.dumps(department_data),
        'current_parent_id': str(department.parent_department.id) if department.parent_department else '',
        'user_code_input': context_user_code,
        'has_sub_departments': has_sub_departments,
    }
    return render(request, 'departments/superuser/department_update.html', context)