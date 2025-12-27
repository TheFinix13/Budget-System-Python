from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.urls import reverse
from django.core.mail import send_mail
from django.conf import settings
from organizations.views import is_system_admin, is_super_admin
from .models import UserInvitation, UserProfile
from .forms import SendInvitationForm, SuperAdminSignupForm


def login_view(request):
    """
    User login view supporting email or username authentication.
    """
    # If user is already authenticated, redirect to dashboard
    if request.user.is_authenticated:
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
                return redirect('home')
            else:
                messages.error(request, 'Your account has been disabled. Please contact support.')
        else:
            messages.error(request, 'Invalid email/username or password. Please try again.')
        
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
