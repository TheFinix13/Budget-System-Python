"""
Context processors for organization-scoped nav and views.
Used so staff with one org (e.g. Upperlink) see "Your organization" instead of "Organizations".
"""
from django.urls import reverse
from .views import is_system_admin, is_super_admin, get_accessible_organizations


def organization_nav(request):
    """
    Add organization nav context for the base template.
    - user_has_single_org: True when user is staff with exactly one organization
    - user_single_organization: that org (for label like "Upperlink") or None
    - organization_home_url: URL for the org home (/org/<slug>/) when single-org; else None
    - organizations_nav_url: URL for the org nav link (org_home vs organizations:list)
    - organizations_nav_label: "Your organization" or org name vs "Organizations"
    """
    context = {
        'user_has_single_org': False,
        'user_single_organization': None,
        'organization_home_url': None,
        'organizations_nav_url': 'organizations:list',
        'organizations_nav_label': 'Organizations',
    }
    if not request.user.is_authenticated:
        return context

    user = request.user
    if is_system_admin(user) or is_super_admin(user):
        return context

    orgs = get_accessible_organizations(user)
    if len(orgs) == 1:
        org = orgs[0]
        context['user_has_single_org'] = True
        context['user_single_organization'] = org
        context['organizations_nav_label'] = org.name  # e.g. "Gifted Hands"
        if org.slug:
            context['organization_home_url'] = reverse('org_home', kwargs={'slug': org.slug})
            context['organizations_nav_url'] = 'org_home'
        else:
            context['organization_home_url'] = reverse('dashboard')
            context['organizations_nav_url'] = 'dashboard'

    return context
