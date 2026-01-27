from django.core.management.base import BaseCommand
from departments.models import Department
from organizations.models import OrganizationType


class Command(BaseCommand):
    help = 'Updates existing departments to mark administrative departments based on organization type defaults'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be updated without making changes',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        if dry_run:
            self.stdout.write(self.style.WARNING('DRY RUN MODE - No changes will be saved\n'))
        else:
            self.stdout.write(self.style.SUCCESS('Updating departments...\n'))

        # Get mapping of organization types to their administrative department names
        org_type_admin_mapping = {}
        
        for org_type in OrganizationType.objects.filter(is_active=True):
            admin_dept_names = []
            default_depts = org_type.default_departments or []
            
            for dept_data in default_depts:
                if isinstance(dept_data, dict):
                    if dept_data.get('is_administrative', False):
                        admin_dept_names.append(dept_data.get('name', '').lower().strip())
                elif isinstance(dept_data, str):
                    # Legacy format - use fallback logic
                    dept_name_lower = dept_data.lower().strip()
                    if dept_name_lower in ['administration', 'admin', 'finance', 'finance & accounting']:
                        admin_dept_names.append(dept_name_lower)
            
            org_type_admin_mapping[org_type.code] = admin_dept_names
            self.stdout.write(f"Organization Type '{org_type.name}': Administrative departments = {admin_dept_names}")

        self.stdout.write("\n" + "="*80 + "\n")

        # Process all departments
        updated_count = 0
        skipped_count = 0
        
        for department in Department.objects.select_related('organization', 'organization__organization_type').all():
            org_type_code = department.organization.organization_type.code if department.organization.organization_type else None
            
            if not org_type_code or org_type_code not in org_type_admin_mapping:
                skipped_count += 1
                continue
            
            admin_dept_names = org_type_admin_mapping[org_type_code]
            dept_name_lower = department.name.lower().strip()
            
            # Check if this department should be administrative
            should_be_admin = dept_name_lower in admin_dept_names
            
            # Only update if the flag needs to change
            if department.is_administrative != should_be_admin:
                self.stdout.write(
                    f"  {'[DRY RUN] ' if dry_run else ''}"
                    f"Updating '{department.name}' ({department.organization.name}): "
                    f"is_administrative {department.is_administrative} -> {should_be_admin}"
                )
                
                if not dry_run:
                    department.is_administrative = should_be_admin
                    department.save(update_fields=['is_administrative'])
                
                updated_count += 1
            else:
                skipped_count += 1

        self.stdout.write("\n" + "="*80 + "\n")
        
        if dry_run:
            self.stdout.write(
                self.style.SUCCESS(
                    f'\nDRY RUN COMPLETE:\n'
                    f'  Would update: {updated_count} departments\n'
                    f'  Would skip: {skipped_count} departments\n'
                    f'\nRun without --dry-run to apply changes.'
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f'\nUpdate complete:\n'
                    f'  Updated: {updated_count} departments\n'
                    f'  Skipped: {skipped_count} departments'
                )
            )

