from django import forms
from django.contrib.auth.models import User
from django.core.validators import EmailValidator
from django.core.exceptions import ValidationError
from .models import UserInvitation, UserProfile, OrganizationMembership


class SendInvitationForm(forms.ModelForm):
    """Form for sending user invitations"""
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'block w-full rounded-lg border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500',
            'placeholder': 'Enter email address'
        }),
        help_text='The email address to send the invitation to'
    )
    
    class Meta:
        model = UserInvitation
        fields = ['email', 'role']
        widgets = {
            'role': forms.Select(attrs={
                'class': 'block w-full rounded-lg border-gray-300 shadow-sm focus:border-indigo-500 focus:ring-indigo-500'
            })
        }
    
    def __init__(self, *args, **kwargs):
        self.inviter = kwargs.pop('inviter', None)
        super().__init__(*args, **kwargs)
        # Only show SUPER_ADMIN for now (we'll add other roles later)
        self.fields['role'].choices = [
            ('SUPER_ADMIN', 'Super Administrator'),
        ]
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            # Check if user already exists
            if User.objects.filter(email=email).exists():
                raise ValidationError('A user with this email already exists.')
            # Check if there's already an active invitation for this email
            if UserInvitation.objects.filter(
                email=email,
                is_active=True,
                used_at__isnull=True
            ).exists():
                raise ValidationError('An active invitation already exists for this email.')
        return email


class SuperAdminSignupForm(forms.Form):
    """Form for SUPER_ADMIN signup"""
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition duration-150 ease-in-out text-gray-900 placeholder-gray-400',
            'placeholder': 'Enter your email address'
        }),
        help_text='This should match the email address the invitation was sent to'
    )
    first_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition duration-150 ease-in-out text-gray-900 placeholder-gray-400',
            'placeholder': 'Enter your first name'
        })
    )
    last_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition duration-150 ease-in-out text-gray-900 placeholder-gray-400',
            'placeholder': 'Enter your last name'
        })
    )
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition duration-150 ease-in-out text-gray-900 placeholder-gray-400',
            'placeholder': 'Create a password'
        }),
        help_text='Password must be at least 8 characters long.'
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition duration-150 ease-in-out text-gray-900 placeholder-gray-400',
            'placeholder': 'Confirm your password'
        })
    )
    phone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition duration-150 ease-in-out text-gray-900 placeholder-gray-400',
            'placeholder': 'Enter your phone number (optional)'
        }),
        help_text='Format: +1234567890 (optional)'
    )
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email and User.objects.filter(email=email).exists():
            raise ValidationError('A user with this email already exists.')
        return email
    
    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise ValidationError('Passwords do not match.')
        if password1 and len(password1) < 8:
            raise ValidationError('Password must be at least 8 characters long.')
        return password2
    
    def save(self, invitation):
        """Create user and profile from form data"""
        email = self.cleaned_data['email']
        password = self.cleaned_data['password1']
        first_name = self.cleaned_data['first_name']
        last_name = self.cleaned_data['last_name']
        phone = self.cleaned_data.get('phone', '')
        
        # Create user
        username = email.split('@')[0]  # Use email prefix as username
        # Ensure username is unique
        base_username = username
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1
        
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )
        
        # Create profile
        profile = UserProfile.objects.create(
            user=user,
            role='SUPER_ADMIN',
            phone=phone
        )
        
        # Mark invitation as used
        invitation.mark_as_used()
        
        return user


class SetPasswordForm(forms.Form):
    """Form for setting password when verifying an organization-created account."""
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900 placeholder-gray-400',
            'placeholder': 'Create a password',
            'autocomplete': 'new-password',
        }),
        help_text='Password must be at least 8 characters long.',
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900 placeholder-gray-400',
            'placeholder': 'Confirm your password',
            'autocomplete': 'new-password',
        }),
    )

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise ValidationError('Passwords do not match.')
        if password1 and len(password1) < 8:
            raise ValidationError('Password must be at least 8 characters long.')
        return password2


# Suggested role titles for type-ahead (e.g. MD, CTO)
ROLE_TITLE_SUGGESTIONS = [
    'MD', 'CTO', 'CEO', 'CFO', 'COO', 'HR', 'HR Manager', 'Department Administrator',
    'Organization Administrator', 'Manager', 'Director', 'Lead', 'Staff',
]


class CompleteProfileForm(forms.Form):
    """Form for org-contact verification: set username, full name, password, and role title."""
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900 placeholder-gray-400',
            'placeholder': 'Choose a username',
            'autocomplete': 'username',
        }),
        help_text='Letters, digits, and @/./+/-/_ only.',
    )
    first_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900 placeholder-gray-400',
            'placeholder': 'First name',
        }),
    )
    last_name = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900 placeholder-gray-400',
            'placeholder': 'Last name',
        }),
    )
    password1 = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(attrs={
            'class': 'block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900 placeholder-gray-400',
            'placeholder': 'Create a password',
            'autocomplete': 'new-password',
        }),
        help_text='Password must be at least 8 characters long.',
    )
    password2 = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={
            'class': 'block w-full pl-10 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900 placeholder-gray-400',
            'placeholder': 'Confirm your password',
            'autocomplete': 'new-password',
        }),
    )
    role_title = forms.CharField(
        label='Role in organization',
        max_length=100,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'block w-full pl-4 pr-3 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 text-gray-900 placeholder-gray-400',
            'placeholder': 'e.g. MD, CTO, CEO',
            'list': 'role-title-suggestions',
            'autocomplete': 'off',
        }),
        help_text='Type your role or title (e.g. MD, CTO). Suggestions will appear as you type.',
    )

    def __init__(self, *args, user=None, membership=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        if user:
            self.fields['username'].initial = getattr(user, 'username', '') or (user.email.split('@')[0] if user.email else '')
            self.fields['first_name'].initial = getattr(user, 'first_name', '')
            self.fields['last_name'].initial = getattr(user, 'last_name', '')
        if membership and getattr(membership, 'role_title', None):
            self.fields['role_title'].initial = membership.role_title

    def clean_username(self):
        import re
        from django.contrib.auth import get_user_model
        User = get_user_model()
        username = self.cleaned_data.get('username', '').strip()
        if not username:
            raise ValidationError('Username is required.')
        if len(username) > 150:
            raise ValidationError('Username is too long.')
        if not re.match(r'^[\w.@+-]+$', username):
            raise ValidationError('Username may only contain letters, digits, and @/./+/-/_ .')
        qs = User.objects.filter(username=username)
        if not qs.exists():
            return username
        if self.user and qs.filter(pk=self.user.pk).exists():
            return username
        raise ValidationError('This username is already taken.')

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise ValidationError('Passwords do not match.')
        if password1 and len(password1) < 8:
            raise ValidationError('Password must be at least 8 characters long.')
        return password2

