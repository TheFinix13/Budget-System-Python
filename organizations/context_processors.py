"""
Context processors for organization-scoped nav and views.
Used so staff with one org (e.g. Upperlink) see "Your organization" instead of "Organizations".
"""
from .views import is_system_admin, is_super_admin, get_accessible_organizations


def organization_nav(request):
    """
    Add organization nav context for the base template.
    - user_has_single_org: True when user is staff with exactly one organization
    - user_single_organization: that org (for label like "Upperlink") or None
    - organizations_nav_url: URL for the org nav link (my_organization vs list)
    - organizations_nav_label: "Your organization" or org name vs "Organizations"
    """
    context = {
        'user_has_single_org': False,
        'user_single_organization': None,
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
        context['user_has_single_org'] = True
        context['user_single_organization'] = orgs[0]
        context['organizations_nav_url'] = 'organizations:my_organization'
        context['organizations_nav_label'] = orgs[0].name  # e.g. "Upperlink"

    return context
