from django.core.management.base import BaseCommand
from departments.models import Department
from organizations.models import OrganizationType


class Command(BaseCommand):
    help = 'Updates existing departments with default descriptions and proper codes based on organization type'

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
            self.stdout.write(self.style.SUCCESS('Updating departments with descriptions and codes...\n'))

        # Build mapping of organization types to their department data
        org_type_dept_mapping = {}
        
        for org_type in OrganizationType.objects.filter(is_active=True):
            dept_mapping = {}
            default_depts = org_type.default_departments or []
            
            for dept_data in default_depts:
                if isinstance(dept_data, dict):
                    dept_name = dept_data.get('name', '').strip()
                    if dept_name:
                        dept_mapping[dept_name.lower()] = {
                            'code': dept_data.get('code', '').strip(),
                            'description': dept_data.get('description', '').strip(),
                            'is_administrative': dept_data.get('is_administrative', False),
                        }
                elif isinstance(dept_data, str):
                    # Legacy format
                    dept_name = dept_data.strip()
                    if dept_name:
                        dept_mapping[dept_name.lower()] = {
                            'code': '',
                            'description': '',
                            'is_administrative': dept_name.lower() in ['administration', 'admin', 'finance', 'finance & accounting'],
                        }
            
            org_type_dept_mapping[org_type.code] = dept_mapping
            self.stdout.write(f"Organization Type '{org_type.name}': {len(dept_mapping)} departments mapped")

        self.stdout.write("\n" + "="*80 + "\n")

        # Process all departments
        updated_descriptions = 0
        updated_codes = 0
        updated_admin_flags = 0
        skipped = 0
        
        # Process top-level departments first, then sub-departments
        top_level_depts = Department.objects.filter(parent_department__isnull=True).select_related('organization', 'organization__organization_type')
        sub_depts = Department.objects.filter(parent_department__isnull=False).select_related('organization', 'organization__organization_type', 'parent_department')
        
        all_depts = list(top_level_depts) + list(sub_depts)
        
        for department in all_depts:
            org_type_code = department.organization.organization_type.code if department.organization.organization_type else None
            
            if not org_type_code or org_type_code not in org_type_dept_mapping:
                skipped += 1
                continue
            
            dept_mapping = org_type_dept_mapping[org_type_code]
            dept_name_lower = department.name.lower().strip()
            needs_update = False
            updates = []
            
            # Check if this is a top-level default department
            if department.parent_department is None and dept_name_lower in dept_mapping:
                dept_info = dept_mapping[dept_name_lower]
                
                # Update description if missing
                if not department.description and dept_info['description']:
                    department.description = dept_info['description']
                    needs_update = True
                    updates.append(f"description: '{dept_info['description'][:50]}...'")
                    updated_descriptions += 1
                
                # Update code if missing or doesn't match default
                if dept_info['code']:
                    if not department.code or department.code != dept_info['code']:
                        # Check if code already exists
                        existing = Department.objects.filter(
                            organization=department.organization,
                            code=dept_info['code']
                        ).exclude(pk=department.pk).exists()
                        
                        if not existing:
                            department.code = dept_info['code']
                            needs_update = True
                            updates.append(f"code: '{dept_info['code']}'")
                            updated_codes += 1
                        else:
                            # Code exists, generate unique one
                            base_code = dept_info['code']
                            suffix = 1
                            new_code = f"{base_code}_{suffix}"
                            while Department.objects.filter(
                                organization=department.organization,
                                code=new_code
                            ).exclude(pk=department.pk).exists():
                                suffix += 1
                                new_code = f"{base_code}_{suffix}"
                            department.code = new_code
                            needs_update = True
                            updates.append(f"code: '{new_code}' (unique)")
                            updated_codes += 1
                
                # Update administrative flag if needed
                if department.is_administrative != dept_info['is_administrative']:
                    department.is_administrative = dept_info['is_administrative']
                    needs_update = True
                    updates.append(f"is_administrative: {dept_info['is_administrative']}")
                    updated_admin_flags += 1
            
            # Handle sub-departments - update code with parent prefix if needed
            elif department.parent_department:
                parent_code = department.parent_department.code or ''
                
                if parent_code:
                    # Check if code needs parent prefix
                    if not department.code or not department.code.startswith(parent_code):
                        base_name = department.name.upper().replace(' ', '_').replace('&', '').replace('/', '_')[:20]
                        new_code = f"{parent_code}_{base_name}"
                        
                        # Ensure uniqueness
                        suffix = 1
                        while Department.objects.filter(
                            organization=department.organization,
                            code=new_code
                        ).exclude(pk=department.pk).exists():
                            new_code = f"{parent_code}_{base_name}_{suffix}"[:50]
                            suffix += 1
                        
                        department.code = new_code
                        needs_update = True
                        updates.append(f"code: '{new_code}' (sub-dept with parent prefix)")
                        updated_codes += 1
                elif not department.code:
                    # Parent has no code, generate from name
                    department.code = department.name.upper().replace(' ', '_').replace('&', '').replace('/', '_')[:45]
                    needs_update = True
                    updates.append(f"code: '{department.code}' (generated)")
                    updated_codes += 1
            
            # Handle top-level departments without default mapping - generate code if missing
            elif not department.code:
                department.code = department.name.upper().replace(' ', '_').replace('&', '').replace('/', '_')[:45]
                needs_update = True
                updates.append(f"code: '{department.code}' (generated)")
                updated_codes += 1
            
            if needs_update:
                self.stdout.write(
                    f"  {'[DRY RUN] ' if dry_run else ''}"
                    f"Updating '{department.name}' ({department.organization.name}): {', '.join(updates)}"
                )
                
                if not dry_run:
                    department.save()
            else:
                skipped += 1

        self.stdout.write("\n" + "="*80 + "\n")
        
        if dry_run:
            self.stdout.write(
                self.style.SUCCESS(
                    f'\nDRY RUN COMPLETE:\n'
                    f'  Would update descriptions: {updated_descriptions} departments\n'
                    f'  Would update codes: {updated_codes} departments\n'
                    f'  Would update admin flags: {updated_admin_flags} departments\n'
                    f'  Would skip: {skipped} departments\n'
                    f'\nRun without --dry-run to apply changes.'
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f'\nUpdate complete:\n'
                    f'  Updated descriptions: {updated_descriptions} departments\n'
                    f'  Updated codes: {updated_codes} departments\n'
                    f'  Updated admin flags: {updated_admin_flags} departments\n'
                    f'  Skipped: {skipped} departments'
                )
            )

