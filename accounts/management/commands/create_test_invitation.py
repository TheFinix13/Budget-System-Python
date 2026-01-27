from django.core.management.base import BaseCommand
from accounts.models import UserInvitation


class Command(BaseCommand):
    help = 'Creates a TEST invitation (no email sent). Use the UI (/accounts/send-invitation/) for real invitations with emails.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--email',
            type=str,
            default='test@example.com',
            help='Email address for the test invitation (default: test@example.com)'
        )
        parser.add_argument(
            '--role',
            type=str,
            default='SUPER_ADMIN',
            choices=['SUPER_ADMIN', 'ORG_ADMIN', 'DEPT_ADMIN', 'USER'],
            help='Role for the test invitation (default: SUPER_ADMIN)'
        )

    def handle(self, *args, **options):
        email = options['email']
        role = options['role']
        
        # Create test invitation (NO EMAIL SENT - this is for testing only)
        invitation = UserInvitation.objects.create(
            email=email,
            role=role
        )
        
        # Get the signup URL
        signup_url = invitation.get_signup_url()
        
        self.stdout.write(self.style.SUCCESS('\n' + '='*70))
        self.stdout.write(self.style.SUCCESS('✓ Test Invitation Created (NO EMAIL SENT)'))
        self.stdout.write(self.style.SUCCESS('='*70))
        self.stdout.write(f'\nEmail: {email}')
        self.stdout.write(f'Role: {role}')
        self.stdout.write(f'Token: {invitation.token}')
        self.stdout.write(self.style.WARNING('\n📋 Signup URL:'))
        self.stdout.write(self.style.SUCCESS(signup_url))
        self.stdout.write(self.style.WARNING('\n' + '='*70))
        self.stdout.write(self.style.WARNING('💡 Copy the URL above and paste it in your browser to test the signup page.'))
        self.stdout.write(self.style.WARNING('📧 For REAL invitations with emails, use: /accounts/send-invitation/'))
        self.stdout.write(self.style.WARNING('='*70 + '\n'))

