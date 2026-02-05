from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.core.mail import send_mail
from django.conf import settings
from organizations.views import is_system_admin, is_super_admin, get_accessible_organizations
from .models import UserInvitation, UserProfile, AccountVerificationToken, OrganizationMembership
from .forms import SendInvitationForm, SuperAdminSignupForm, SetPasswordForm, CompleteProfileForm, ROLE_TITLE_SUGGESTIONS


def login_view(request):
    """
    User login view supporting email or username authentication.
    """
    # If user is already authenticated, redirect to org home or superuser home
    if request.user.is_authenticated:
        user = request.user
        if not is_system_admin(user) and not is_super_admin(user):
            orgs = get_accessible_organizations(user)
            if len(orgs) == 1:
                org = orgs[0]
                if not org.slug:
                    org.save()
                return redirect('org_home', slug=org.slug)
        return redirect('home')
    
    if request.method == 'POST':
        email_or_username = request.POST.get('email_or_username', '').strip()
        password = request.POST.get('password', '')
        
        if not email_or_username or not password:
            messages.error(request, 'Please provide both email/username and password.')
            return render(request, 'accounts/login.html', {
                'email_or_username': email_or_username
            })
        
        # Authenticate user
        user = authenticate(request, username=email_or_username, password=password)
        
        if user is not None:
            if user.is_active:
                login(request, user)
                # Get next URL from POST or GET parameter
                next_url = request.POST.get('next') or request.GET.get('next')
                if next_url:
                    return redirect(next_url)
                messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
                # Single-org staff see their org home at /org/<slug>/; others see superuser dashboard at /
                if not is_system_admin(user) and not is_super_admin(user):
                    orgs = get_accessible_organizations(user)
                    if len(orgs) == 1:
                        org = orgs[0]
                        if not org.slug:
                            org.save()
                        return redirect('org_home', slug=org.slug)
                return redirect('home')
            else:
                messages.error(request, 'Your account has been disabled. Please contact support.')
        else:
            messages.error(request, 'Invalid email/username or password. Please try again.')
            messages.info(request, 'If you received a verification or invitation link by email, use that link first to set your password, then sign in here.')
        
        return render(request, 'accounts/login.html', {
            'email_or_username': email_or_username
        })
    
    return render(request, 'accounts/login.html')


def logout_view(request):
    """
    User logout view.
    """
    if request.user.is_authenticated:
        logout(request)
        messages.success(request, 'You have been successfully logged out.')
    return redirect('accounts:login')


@login_required
def send_invitation(request):
    """
    View for SYSTEM_ADMIN and SUPER_ADMIN to send user invitations.
    """
    # Check permissions
    if not is_system_admin(request.user) and not is_super_admin(request.user):
        messages.error(request, 'You do not have permission to send invitations.')
        return redirect('home')
    
    if request.method == 'POST':
        form = SendInvitationForm(request.POST, inviter=request.user)
        if form.is_valid():
            invitation = form.save(commit=False)
            invitation.invited_by = request.user
            invitation.save()
            
            # Send invitation email
            try:
                signup_url = invitation.get_signup_url(request)
                send_mail(
                    subject='Invitation to Join Budget System V3',
                    message=f'''You have been invited to join Budget System V3 as a {invitation.get_role_display()}.

Click the link below to complete your registration:
{signup_url}

This invitation will expire in 7 days.

If you did not request this invitation, please ignore this email.
''',
                    from_email=settings.DEFAULT_FROM_EMAIL if hasattr(settings, 'DEFAULT_FROM_EMAIL') else 'noreply@budgetv3.com',
                    recipient_list=[invitation.email],
                    fail_silently=False,
                )
                messages.success(
                    request, 
                    f'Invitation sent successfully to {invitation.email}. The invitation will expire in 7 days.'
                )
                return redirect('accounts:send_invitation')
            except Exception as e:
                messages.error(request, f'Failed to send invitation email: {str(e)}')
                invitation.delete()  # Delete invitation if email fails
    else:
        form = SendInvitationForm(inviter=request.user)
    
    # Get recent invitations
    recent_invitations = UserInvitation.objects.filter(
        invited_by=request.user
    ).order_by('-created_at')[:10]
    
    context = {
        'form': form,
        'recent_invitations': recent_invitations,
    }
    return render(request, 'accounts/send_invitation.html', context)


def verify_and_set_password(request):
    """
    Verify account and complete profile for organization-created users.
    Linked from the email sent when a superuser creates an organization with a contact email.
    User sets username, full name, password, and role in the organization.
    """
    if request.user.is_authenticated:
        return redirect('home')

    token_value = request.GET.get('token')
    if not token_value:
        messages.error(request, 'Invalid verification link. Please use the link sent to your email.')
        return redirect('accounts:login')

    try:
        verification = AccountVerificationToken.objects.get(token=token_value)
    except AccountVerificationToken.DoesNotExist:
        messages.error(request, 'Invalid or expired verification link. Please contact your administrator.')
        return redirect('accounts:login')

    if not verification.is_valid:
        if verification.used_at:
            messages.info(request, 'This link has already been used. You can sign in with your password.')
        else:
            messages.error(request, 'This verification link has expired. Please contact your administrator for a new link.')
        return redirect('accounts:login')

    user = verification.user
    # First active membership (org they're joining as contact)
    membership = (
        OrganizationMembership.objects.filter(user=user, is_active=True)
        .select_related('organization')
        .first()
    )
    organization = membership.organization if membership else None
    organization_name = organization.name if organization else None
    account_type_display = membership.get_role_display() if membership else None

    if request.method == 'POST':
        form = CompleteProfileForm(request.POST, user=user, membership=membership)
        if form.is_valid():
            user.username = form.cleaned_data['username'].strip()
            user.first_name = form.cleaned_data['first_name'].strip()
            user.last_name = form.cleaned_data['last_name'].strip()
            user.set_password(form.cleaned_data['password1'])
            user.is_active = True
            user.save()
            if hasattr(user, 'profile'):
                user.profile.is_verified = True
                user.profile.save(update_fields=['is_verified'])
            if membership and form.cleaned_data.get('role_title') is not None:
                membership.role_title = form.cleaned_data['role_title'].strip()[:100]
                membership.save(update_fields=['role_title'])
            verification.mark_as_used()
            messages.success(request, 'Your account is ready. You can now sign in.')
            return redirect('accounts:login')
    else:
        form = CompleteProfileForm(user=user, membership=membership)

    context = {
        'form': form,
        'email': user.email,
        'organization': organization,
        'organization_name': organization_name,
        'account_type_display': account_type_display,
        'role_title_suggestions': ROLE_TITLE_SUGGESTIONS,
        'verification': verification,
    }
    return render(request, 'accounts/verify_and_set_password.html', context)


def signup_view(request):
    """
    User signup view with token validation.
    """
    # If user is already authenticated, redirect to dashboard
    if request.user.is_authenticated:
        return redirect('home')
    
    token = request.GET.get('token')
    
    if not token:
        messages.error(request, 'Invalid signup link. Please use the invitation link sent to your email.')
        return redirect('accounts:login')
    
    try:
        invitation = UserInvitation.objects.get(token=token)
    except UserInvitation.DoesNotExist:
        messages.error(request, 'Invalid invitation token. Please request a new invitation.')
        return redirect('accounts:login')
    
    # Validate invitation
    if not invitation.is_valid:
        if invitation.used_at:
            messages.error(request, 'This invitation has already been used.')
        elif invitation.is_expired:
            messages.error(request, 'This invitation has expired. Please request a new invitation.')
        else:
            messages.error(request, 'This invitation is no longer valid.')
        return redirect('accounts:login')
    
    # Handle different roles (for now, only SUPER_ADMIN)
    if invitation.role == 'SUPER_ADMIN':
        form_class = SuperAdminSignupForm
    else:
        messages.error(request, 'This role is not yet supported for signup.')
        return redirect('accounts:login')
    
    if request.method == 'POST':
        form = form_class(request.POST)
        if form.is_valid():
            # Validate email matches invitation
            if form.cleaned_data['email'].lower() != invitation.email.lower():
                messages.error(request, 'Email address must match the invitation email.')
                return render(request, 'accounts/signup.html', {
                    'form': form,
                    'invitation': invitation,
                    'role': invitation.role
                })
            
            # Create user
            user = form.save(invitation)
            
            # Auto-login user
            login(request, user)
            
            messages.success(request, f'Welcome! Your account has been created successfully as a {invitation.get_role_display()}.')
            return redirect('home')
    else:
        # Pre-fill email from invitation
        form = form_class(initial={'email': invitation.email})
    
    context = {
        'form': form,
        'invitation': invitation,
        'role': invitation.role,
    }
    return render(request, 'accounts/signup.html', context)
