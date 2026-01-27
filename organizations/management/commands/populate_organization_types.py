from django.core.management.base import BaseCommand
from organizations.models import OrganizationType


class Command(BaseCommand):
    help = 'Populates the database with default organization types and their presets'

    def handle(self, *args, **options):
        organization_types_data = [
            {
                'name': 'Private Company',
                'code': 'PRIVATE_COMPANY',
                'description': 'Private companies and businesses',
                'default_departments': [
                    {
                        'name': 'Finance',
                        'code': 'FIN',
                        'is_administrative': True,
                        'description': 'Manages financial planning, accounting, budgeting, and financial reporting for the organization.'
                    },
                    {
                        'name': 'Human Resources',
                        'code': 'HR',
                        'is_administrative': False,
                        'description': 'Handles recruitment, employee relations, payroll, benefits administration, and organizational development.'
                    },
                    {
                        'name': 'Operations',
                        'code': 'OPS',
                        'is_administrative': False,
                        'description': 'Oversees day-to-day business operations, process improvement, and operational efficiency.'
                    },
                    {
                        'name': 'Sales',
                        'code': 'SAL',
                        'is_administrative': False,
                        'description': 'Manages sales activities, customer relationships, revenue generation, and sales team performance.'
                    },
                    {
                        'name': 'Marketing',
                        'code': 'MKT',
                        'is_administrative': False,
                        'description': 'Develops and executes marketing strategies, brand management, advertising, and market research.'
                    },
                    {
                        'name': 'IT',
                        'code': 'IT',
                        'is_administrative': False,
                        'description': 'Manages information technology infrastructure, systems, security, and technical support.'
                    },
                ],
                'default_budget_categories': ['Payroll', 'Operations', 'Marketing', 'Research & Development', 'Capital Expenditure', 'General & Administrative'],
                'required_fields': ['registration_number', 'tax_id', 'business_license_number', 'industry_classification', 'legal_entity_type'],
                'fiscal_year_template': {'start_month': 1, 'start_day': 1, 'end_month': 12, 'end_day': 31, 'default_type': 'calendar_year'}
            },
            {
                'name': 'Bank/Financial Institution',
                'code': 'BANK',
                'description': 'Banks and financial institutions',
                'default_departments': [
                    {
                        'name': 'Administration',
                        'code': 'ADMIN',
                        'is_administrative': True,
                        'description': 'Oversees organizational strategy, executive management, and administrative functions.'
                    },
                    {
                        'name': 'Retail Banking',
                        'code': 'RET',
                        'is_administrative': False,
                        'description': 'Manages consumer banking services, personal accounts, loans, and retail customer relationships.'
                    },
                    {
                        'name': 'Commercial Banking',
                        'code': 'COM',
                        'is_administrative': False,
                        'description': 'Handles business banking services, commercial loans, and corporate client relationships.'
                    },
                    {
                        'name': 'Investment Banking',
                        'code': 'INV',
                        'is_administrative': False,
                        'description': 'Provides investment advisory services, capital markets, and corporate finance solutions.'
                    },
                    {
                        'name': 'Risk Management',
                        'code': 'RSK',
                        'is_administrative': False,
                        'description': 'Identifies, assesses, and mitigates financial and operational risks across the organization.'
                    },
                    {
                        'name': 'Compliance',
                        'code': 'CMP',
                        'is_administrative': False,
                        'description': 'Ensures adherence to regulatory requirements, industry standards, and internal policies.'
                    },
                    {
                        'name': 'Operations',
                        'code': 'OPS',
                        'is_administrative': False,
                        'description': 'Manages banking operations, transaction processing, and operational infrastructure.'
                    },
                ],
                'default_budget_categories': ['Loan Loss Reserves', 'Regulatory Compliance', 'Technology Infrastructure', 'Personnel', 'Marketing', 'Operations'],
                'required_fields': ['banking_license_number', 'regulatory_body_registration', 'fdic_number', 'risk_management_compliance'],
                'fiscal_year_template': {'start_month': 1, 'start_day': 1, 'end_month': 12, 'end_day': 31, 'default_type': 'calendar_year'}
            },
            {
                'name': 'Governmental Body',
                'code': 'GOVERNMENT',
                'description': 'Government entities at federal, state, or local level',
                'default_departments': [
                    {
                        'name': 'Administration',
                        'code': 'ADMIN',
                        'is_administrative': True,
                        'description': 'Oversees government operations, policy implementation, and administrative services.'
                    },
                    {
                        'name': 'Public Works',
                        'code': 'PWR',
                        'is_administrative': False,
                        'description': 'Manages infrastructure projects, maintenance of public facilities, and utilities.'
                    },
                    {
                        'name': 'Public Safety',
                        'code': 'SAFETY',
                        'is_administrative': False,
                        'description': 'Ensures public safety through law enforcement, emergency services, and safety programs.'
                    },
                    {
                        'name': 'Health & Human Services',
                        'code': 'HHS',
                        'is_administrative': False,
                        'description': 'Provides health services, social services, and support programs for residents.'
                    },
                    {
                        'name': 'Planning & Development',
                        'code': 'PLANNING',
                        'is_administrative': False,
                        'description': 'Manages urban planning, zoning, economic development, and community growth initiatives.'
                    },
                    {
                        'name': 'Finance',
                        'code': 'FIN',
                        'is_administrative': True,
                        'description': 'Manages government finances, budgeting, accounting, and financial reporting.'
                    },
                ],
                'default_budget_categories': ['Personnel Services', 'Operating Expenses', 'Capital Outlay', 'Debt Service', 'Grants', 'Contracted Services'],
                'required_fields': ['government_entity_id', 'jurisdiction_level', 'budget_authority_code', 'fiscal_year_start', 'fiscal_year_end'],
                'fiscal_year_template': {'start_month': 7, 'start_day': 1, 'end_month': 6, 'end_day': 30, 'default_type': 'fiscal_year'}
            },
            {
                'name': 'School/Educational Institution',
                'code': 'SCHOOL',
                'description': 'Schools and educational institutions',
                'default_departments': [
                    {
                        'name': 'Administration',
                        'code': 'ADMIN',
                        'is_administrative': True,
                        'description': 'Oversees school operations, policy implementation, and administrative functions.'
                    },
                    {
                        'name': 'Academic Affairs',
                        'code': 'ACA',
                        'is_administrative': False,
                        'description': 'Manages curriculum development, faculty affairs, academic programs, and educational standards.'
                    },
                    {
                        'name': 'Student Services',
                        'code': 'STU',
                        'is_administrative': False,
                        'description': 'Provides student support services, counseling, enrollment, and student life programs.'
                    },
                    {
                        'name': 'Facilities',
                        'code': 'FAC',
                        'is_administrative': False,
                        'description': 'Manages building maintenance, groundskeeping, and facility operations.'
                    },
                    {
                        'name': 'Athletics',
                        'code': 'ATH',
                        'is_administrative': False,
                        'description': 'Oversees athletic programs, sports teams, and physical education activities.'
                    },
                    {
                        'name': 'Library',
                        'code': 'LIB',
                        'is_administrative': False,
                        'description': 'Manages library resources, research services, and information literacy programs.'
                    },
                ],
                'default_budget_categories': ['Instruction', 'Support Services', 'Operations & Maintenance', 'Student Services', 'Capital Projects', 'Athletics'],
                'required_fields': ['school_district_id', 'accreditation_number', 'student_enrollment_count', 'grade_levels_served'],
                'fiscal_year_template': {'start_month': 7, 'start_day': 1, 'end_month': 6, 'end_day': 30, 'default_type': 'fiscal_year'}
            },
            {
                'name': 'Clinic/Healthcare Facility',
                'code': 'CLINIC',
                'description': 'Healthcare facilities and clinics',
                'default_departments': [
                    {
                        'name': 'Administration',
                        'code': 'ADMIN',
                        'is_administrative': True,
                        'description': 'Oversees clinic operations, policy implementation, and administrative functions.'
                    },
                    {
                        'name': 'Medical Services',
                        'code': 'MED',
                        'is_administrative': False,
                        'description': 'Provides medical care, diagnosis, treatment, and patient care services.'
                    },
                    {
                        'name': 'Nursing',
                        'code': 'NUR',
                        'is_administrative': False,
                        'description': 'Manages nursing staff, patient care coordination, and nursing services.'
                    },
                    {
                        'name': 'Pharmacy',
                        'code': 'PHA',
                        'is_administrative': False,
                        'description': 'Handles medication dispensing, pharmaceutical services, and medication management.'
                    },
                    {
                        'name': 'Laboratory',
                        'code': 'LAB',
                        'is_administrative': False,
                        'description': 'Conducts diagnostic testing, lab analysis, and medical laboratory services.'
                    },
                    {
                        'name': 'Billing',
                        'code': 'BIL',
                        'is_administrative': False,
                        'description': 'Manages patient billing, insurance claims, and revenue cycle operations.'
                    },
                ],
                'default_budget_categories': ['Personnel', 'Medical Supplies', 'Equipment', 'Facilities', 'Insurance', 'Compliance'],
                'required_fields': ['healthcare_facility_license', 'medicare_provider_number', 'medicaid_provider_number', 'medical_specialty', 'number_of_beds'],
                'fiscal_year_template': {'start_month': 1, 'start_day': 1, 'end_month': 12, 'end_day': 31, 'default_type': 'calendar_year'}
            },
            {
                'name': 'Non-Profit Organization',
                'code': 'NONPROFIT',
                'description': 'Non-profit organizations',
                'default_departments': [
                    {
                        'name': 'Administration',
                        'code': 'ADMIN',
                        'is_administrative': True,
                        'description': 'Oversees organizational operations, policy implementation, and administrative functions.'
                    },
                    {
                        'name': 'Programs',
                        'code': 'PRG',
                        'is_administrative': False,
                        'description': 'Develops and manages program services, community outreach, and mission delivery.'
                    },
                    {
                        'name': 'Development/Fundraising',
                        'code': 'DEV',
                        'is_administrative': False,
                        'description': 'Manages fundraising activities, donor relations, grant writing, and development strategies.'
                    },
                    {
                        'name': 'Marketing',
                        'code': 'MKT',
                        'is_administrative': False,
                        'description': 'Develops marketing strategies, communications, public relations, and brand awareness.'
                    },
                    {
                        'name': 'Volunteer Coordination',
                        'code': 'VOLUNTEER',
                        'is_administrative': False,
                        'description': 'Recruits, manages, and coordinates volunteer activities and volunteer programs.'
                    },
                    {
                        'name': 'Finance',
                        'code': 'FIN',
                        'is_administrative': True,
                        'description': 'Manages financial planning, accounting, budgeting, and financial reporting.'
                    },
                ],
                'default_budget_categories': ['Program Expenses', 'Administrative Expenses', 'Fundraising Expenses', 'Capital Expenses', 'Grants & Donations'],
                'required_fields': ['tax_exempt_status_number', 'ein', 'mission_statement', 'board_of_directors'],
                'fiscal_year_template': {'start_month': 1, 'start_day': 1, 'end_month': 12, 'end_day': 31, 'default_type': 'calendar_year'}
            },
        ]

        created_count = 0
        updated_count = 0

        for org_type_data in organization_types_data:
            org_type, created = OrganizationType.objects.update_or_create(
                code=org_type_data['code'],
                defaults={
                    'name': org_type_data['name'],
                    'description': org_type_data['description'],
                    'default_departments': org_type_data['default_departments'],
                    'default_budget_categories': org_type_data['default_budget_categories'],
                    'required_fields': org_type_data['required_fields'],
                    'fiscal_year_template': org_type_data['fiscal_year_template'],
                    'is_active': True
                }
            )
            
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f'Created organization type: {org_type.name}'))
            else:
                updated_count += 1
                self.stdout.write(self.style.WARNING(f'Updated organization type: {org_type.name}'))

        self.stdout.write(
            self.style.SUCCESS(
                f'\nSuccessfully processed {len(organization_types_data)} organization types. '
                f'Created: {created_count}, Updated: {updated_count}'
            )
        )
