from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator

from django_countries.fields import CountryField
from django_countries.widgets import CountrySelectWidget

from .models import Organization, OrganizationType
from .constants import CURRENCY_CHOICES, TIMEZONE_CHOICES
from .country_states import get_states_for_country
from datetime import date
from django.utils import timezone
from django.forms import Select, HiddenInput, TextInput, Textarea, EmailInput, NumberInput


class OrganizationTypeSelectionForm(forms.Form):
    """Form for selecting organization type"""
    organization_type = forms.ModelChoiceField(
        queryset=OrganizationType.objects.filter(is_active=True),
        empty_label="Select Organization Type",
        widget=forms.Select(attrs={
            'class': 'form-control',
            'id': 'id_organization_type'
        }),
        help_text="Select the type of organization you want to create"
    )


class OrganizationCreateForm(forms.ModelForm):
    """Form for creating a new organization. Uses HiddenInput for type assumption."""

    # Basic information
    organization_type = forms.ModelChoiceField(
        queryset=OrganizationType.objects.filter(is_active=True),
        # Use HiddenInput here, as this form is likely presented after selection,
        # and the type is fixed for creation.
        widget=HiddenInput()
    )
    name = forms.CharField(
        max_length=255,
        widget=TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter organization name'
        }),
        help_text="Full legal name of the organization"
    )
    registration_number = forms.CharField(
        max_length=100,
        widget=TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Registration/Tax ID number'
        }),
        help_text="Unique registration or tax ID number"
    )

    # Contact information
    email = forms.EmailField(
        widget=EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'contact@organization.com'
        }),
        help_text="Primary contact email for the organization"
    )
    
    # Email domain for staff validation
    email_domain = forms.CharField(
        max_length=255,
        required=False,
        widget=TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., upperlinkllc.com, ACCESSBANKPLC.com',
            'id': 'id_email_domain'
        }),
        help_text="Organization's email domain. Staff emails must match this domain (subdomains allowed). Leave blank to auto-detect from contact email above."
    )
    
    # Email format pattern (optional)
    email_format_pattern = forms.CharField(
        max_length=255,
        required=False,
        widget=TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'e.g., {firstname}.{lastname}@domain.com',
            'id': 'id_email_format_pattern'
        }),
        help_text="Optional: Email format pattern. Use {firstname}, {lastname}, {f} (first initial), {l} (last initial). Leave blank for flexible format."
    )
    phone = forms.CharField(
        max_length=20,
        validators=[RegexValidator(
            regex=r'^\+?1?\d{9,15}$',
            message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
        )],
        widget=TextInput(attrs={
            'class': 'form-control',
            'placeholder': '+1234567890'
        })
    )

    # Address
    address = forms.CharField(
        widget=Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Street address'
        })
    )
    city = forms.CharField(
        max_length=100,
        widget=TextInput(attrs={
            'class': 'form-control city-input',
            'placeholder': 'City'
        })
    )
    # State/Province field - uses CharField but rendered as Select widget for dynamic population
    # We use CharField to avoid validation issues - it accepts any string value
    # JavaScript populates the dropdown dynamically via AJAX
    state_province = forms.CharField(
        max_length=100,
        required=True,
        widget=Select(
            attrs={
                'class': 'form-control state-input',
                'id': 'id_state_province'
            },
            choices=[]  # Empty choices - populated dynamically via JavaScript
        )
    )

    # state_province = forms.CharField(
    #     max_length=100,
    #     required=False,
    #     widget=TextInput(attrs={
    #         'class': 'form-control state-input',
    #         'placeholder': 'State/Province'
    #     })
    # )

    # Country is now a dropdown using django-countries (flag shown via Unicode emoji in template)
    _country_layout = '<div class="block w-full">{widget}</div>'
    country = CountryField(blank_label="Select Country").formfield(
        widget=CountrySelectWidget(
            layout=_country_layout,
            attrs={
                'class': 'block w-full px-4 py-3 border border-gray-300 rounded-xl shadow-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 transition-all bg-white',
                'id': 'id_country'
            }
        )
    )

    # country = forms.CharField(
    #     max_length=100,
    #     initial='United States',
    #     widget=TextInput(attrs={
    #         'class': 'form-control',
    #         'placeholder': 'Country'
    #     })
    # )

    postal_code = forms.CharField(
        max_length=20,
        widget=TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Postal/ZIP code'
        })
    )

    # Fiscal year settings
    fiscal_year_start = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        }),
        help_text="Start date of the fiscal year"
    )
    fiscal_year_end = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date'
        }),
        help_text="End date of the fiscal year"
    )

    # Organization settings
    default_currency = forms.ChoiceField(
        choices=[],
        initial='USD',
        widget=Select(attrs={
            'class': 'form-control',
            'id': 'id_default_currency'
        }),
        help_text="ISO currency code (e.g., USD, EUR, GBP)"
    )
    timezone = forms.ChoiceField(
        choices=[],
        initial='America/New_York',
        widget=Select(attrs={
            'class': 'form-control',
            'id': 'id_timezone'
        }),
        help_text="Organization timezone (IANA timezone database)"
    )

    # Additional metadata fields (organization type specific)
    metadata = forms.JSONField(
        required=False,
        widget=HiddenInput()
    )

    class Meta:
        model = Organization
        fields = [
            'organization_type', 'name', 'registration_number',
            'email', 'email_domain', 'email_format_pattern', 'phone', 'address', 'city', 'state_province',
            'country', 'postal_code', 'fiscal_year_start', 'fiscal_year_end',
            'default_currency', 'timezone', 'metadata'
        ]

    def __init__(self, *args, **kwargs):
        organization_type = kwargs.pop('organization_type', None)
        super().__init__(*args, **kwargs)
        
        # Populate currency and timezone choices
        self.fields['default_currency'].choices = CURRENCY_CHOICES
        self.fields['timezone'].choices = TIMEZONE_CHOICES
        
        # Dynamically populate state_province widget choices based on country
        # This prevents Django from validating against empty choices
        # Also make field conditionally required based on whether country has states
        if self.is_bound and 'country' in self.data:
            # Form is being submitted - get states for the submitted country
            country_code = self.data.get('country', '').upper().strip()
            if country_code:
                states = get_states_for_country(country_code)
                if states:
                    # Update widget choices to include all states for this country
                    state_choices = [(state[0], state[1]) for state in states]
                    self.fields['state_province'].widget.choices = state_choices
                    self.fields['state_province'].required = True
                else:
                    # No states for this country - make field not required
                    self.fields['state_province'].required = False
                    self.fields['state_province'].widget.choices = [('', 'N/A - No states/provinces for this country')]
        elif self.instance and self.instance.pk and self.instance.country:
            # Update form - populate states based on existing country
            country_code = str(self.instance.country.code) if hasattr(self.instance.country, 'code') else str(self.instance.country)
            country_code = country_code.upper().strip()
            states = get_states_for_country(country_code)
            if states:
                state_choices = [(state[0], state[1]) for state in states]
                self.fields['state_province'].widget.choices = state_choices
                self.fields['state_province'].required = True
            else:
                # No states for this country - make field not required
                self.fields['state_province'].required = False
                self.fields['state_province'].widget.choices = [('', 'N/A - No states/provinces for this country')]

        # # --- MODIFICATION START ---
        # # If this is an update form (self.instance exists), and the state_province
        # # value is present, we must explicitly set the initial choices for the Select widget
        # # to ensure the current value is correctly rendered as a selected option
        # # before the JS runs on the client.
        # if self.instance and self.instance.state_province:
        #     current_state = self.instance.state_province
        #     # We set the choices to include the currently saved value.
        #     # The JS will run after page load and overwrite this with the full list.
        #     self.fields['state_province'].choices = [
        #         ('', 'Select Country First'),
        #         (current_state, current_state)
        #     ]
        #     self.fields['state_province'].initial = current_state
        # # --- MODIFICATION END ---

        if organization_type:
            self.organization_type_instance = organization_type
            # Set fiscal year defaults from organization type template
            template = organization_type.fiscal_year_template
            current_year = timezone.now().year

            if template.get('default_type') == 'fiscal_year':
                start_month = template.get('start_month', 7)
                start_day = template.get('start_day', 1)
                end_month = template.get('end_month', 6)
                end_day = template.get('end_day', 30)
                fiscal_year_start = date(current_year, start_month, start_day)
                # Need to handle potential year wrapping correctly for fiscal year end
                if start_month > end_month:
                    fiscal_year_end = date(current_year + 1, end_month, end_day)
                else:
                    fiscal_year_end = date(current_year, end_month, end_day)
            else:  # Calendar year logic or default
                start_month = template.get('start_month', 1)
                start_day = template.get('start_day', 1)
                end_month = template.get('end_month', 12)
                end_day = template.get('end_day', 31)
                fiscal_year_start = date(current_year, start_month, start_day)
                fiscal_year_end = date(current_year, end_month, end_day)

            self.fields['fiscal_year_start'].initial = fiscal_year_start
            self.fields['fiscal_year_end'].initial = fiscal_year_end
            self.fields['organization_type'].initial = organization_type.id

            # Add organization type specific required fields
            self._add_organization_type_fields(organization_type)

    def _add_organization_type_fields(self, org_type):
        """Add dynamic fields based on organization type requirements"""
        required_fields = org_type.required_fields or []

        # Common additional fields for different organization types
        field_mappings = {
            'tax_id': forms.CharField(
                max_length=100,
                required='tax_id' in required_fields,
                widget=TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': 'Tax ID (EIN/SSN)'
                }),
                help_text="Tax identification number"
            ),
            'business_license_number': forms.CharField(
                max_length=100,
                required='business_license_number' in required_fields,
                widget=TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': 'Business License Number'
                })
            ),
            'industry_classification': forms.CharField(
                max_length=100,
                required='industry_classification' in required_fields,
                widget=TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': 'Industry Classification'
                })
            ),
            'legal_entity_type': forms.ChoiceField(
                choices=[
                    ('LLC', 'LLC'),
                    ('Corporation', 'Corporation'),
                    ('Partnership', 'Partnership'),
                    ('Sole Proprietorship', 'Sole Proprietorship'),
                    ('Other', 'Other')
                ],
                required='legal_entity_type' in required_fields,
                widget=Select(attrs={
                    'class': 'form-control'
                })
            ),
            'banking_license_number': forms.CharField(
                max_length=100,
                required='banking_license_number' in required_fields,
                widget=TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': 'Banking License Number'
                })
            ),
            'regulatory_body_registration': forms.CharField(
                max_length=100,
                required='regulatory_body_registration' in required_fields,
                widget=TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': 'Regulatory Body Registration'
                })
            ),
            'government_entity_id': forms.CharField(
                max_length=100,
                required='government_entity_id' in required_fields,
                widget=TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': 'Government Entity ID'
                })
            ),
            'jurisdiction_level': forms.ChoiceField(
                choices=[
                    ('Federal', 'Federal'),
                    ('State', 'State'),
                    ('Local', 'Local')
                ],
                required='jurisdiction_level' in required_fields,
                widget=Select(attrs={
                    'class': 'form-control'
                })
            ),
            'school_district_id': forms.CharField(
                max_length=100,
                required='school_district_id' in required_fields,
                widget=TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': 'School District ID'
                })
            ),
            'student_enrollment_count': forms.IntegerField(
                required='student_enrollment_count' in required_fields,
                widget=NumberInput(attrs={
                    'class': 'form-control',
                    'placeholder': 'Number of students'
                }),
                min_value=0
            ),
            'healthcare_facility_license': forms.CharField(
                max_length=100,
                required='healthcare_facility_license' in required_fields,
                widget=TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': 'Healthcare Facility License Number'
                })
            ),
            'medicare_provider_number': forms.CharField(
                max_length=100,
                required='medicare_provider_number' in required_fields,
                widget=TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': 'Medicare Provider Number'
                })
            ),
            'tax_exempt_status_number': forms.CharField(
                max_length=100,
                required='tax_exempt_status_number' in required_fields,
                widget=TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': '501(c) Tax-Exempt Status Number'
                })
            ),
            'ein': forms.CharField(
                max_length=100,
                required='ein' in required_fields,
                widget=TextInput(attrs={
                    'class': 'form-control',
                    'placeholder': 'EIN (Employer Identification Number)'
                })
            ),
        }

        # Add fields that are required for this organization type
        for field_name in required_fields:
            if field_name in field_mappings:
                self.fields[field_name] = field_mappings[field_name]

    def clean_registration_number(self):
        registration_number = self.cleaned_data.get('registration_number')
        if registration_number:
            # Check if registration number already exists
            if Organization.objects.filter(registration_number=registration_number).exists():
                if not self.instance or self.instance.registration_number != registration_number:
                    raise ValidationError("An organization with this registration number already exists.")
        return registration_number

    def clean_state_province(self):
        """
        Clean state_province - accept any value since it's dynamically populated via JavaScript.
        If country has no states, allow empty value.
        """
        state_value = self.cleaned_data.get('state_province', '')
        
        if state_value:
            state_value = str(state_value).strip()
            # If value is "N/A" or empty string, return empty
            if state_value.lower() in ['', 'n/a', 'n/a - no states/provinces for this country']:
                return ''
        
        # Accept any string value - CharField doesn't validate against widget choices
        return state_value or ''
    
    def clean(self):
        """
        Override clean to handle state_province validation based on country and fiscal year validation.
        """
        cleaned_data = super().clean()
        state_value = cleaned_data.get('state_province', '')
        country = cleaned_data.get('country', '')
        
        # If country is provided, check if it has states
        if country:
            country_code = str(country).upper().strip() if hasattr(country, 'code') else str(country).upper().strip()
            states = get_states_for_country(country_code)
            
            # If country has no states, allow empty value (don't require state_province)
            if not states:
                # Set state_province to empty if it's "N/A" or similar
                if not state_value or str(state_value).strip().lower() in ['', 'n/a', 'n/a - no states/provinces for this country']:
                    cleaned_data['state_province'] = ''
        
        fiscal_year_start = cleaned_data.get('fiscal_year_start')
        fiscal_year_end = cleaned_data.get('fiscal_year_end')

        # Check for the hidden field value if it exists (i.e., this is an update form submission)
        if 'hidden_organization_type' in self.fields and 'hidden_organization_type' in cleaned_data:
            cleaned_data['organization_type'] = cleaned_data['hidden_organization_type']
            del cleaned_data['hidden_organization_type']

        if fiscal_year_start and fiscal_year_end:
            if fiscal_year_end <= fiscal_year_start:
                # Add a specific check to allow end date before start date if it's a fiscal year
                start_year = fiscal_year_start.year
                end_year = fiscal_year_end.year

                # If they are in the same year, the end must be after the start
                if start_year == end_year and fiscal_year_end <= fiscal_year_start:
                    raise ValidationError({
                        'fiscal_year_end': 'Fiscal year end date must be after start date when in the same calendar year.'
                    })
                # If end is more than one year after start, it's also wrong
                if end_year > start_year + 1:
                    raise ValidationError({
                        'fiscal_year_end': 'Fiscal year cannot span more than 12 months (i.e., must end in the year it starts or the subsequent year).'
                    })

        # Auto-detect email domain from contact email if not provided
        email = cleaned_data.get('email')
        email_domain = cleaned_data.get('email_domain', '').strip()
        
        if email and not email_domain:
            # Extract domain from contact email
            if '@' in email:
                auto_detected_domain = email.split('@')[1].strip()
                cleaned_data['email_domain'] = auto_detected_domain
        elif email_domain:
            # Validate that the provided domain matches the contact email domain (optional check)
            if email and '@' in email:
                contact_domain = email.split('@')[1].strip().lower()
                provided_domain = email_domain.lower().strip()
                # Warn if they don't match, but don't block (org might use different domain for staff)
                if contact_domain != provided_domain:
                    # This is just informational - we allow it in case org uses different domains
                    pass

        # Collect organization type specific fields into metadata
        org_type = cleaned_data.get('organization_type')
        if org_type:
            metadata = {}
            # Need to ensure we get the required fields list from the ORM object if not passed via __init__
            if hasattr(self, 'organization_type_instance'):
                required_fields = self.organization_type_instance.required_fields or []
            else:
                required_fields = org_type.required_fields or []

            for field_name in required_fields:
                if field_name in self.fields and field_name in cleaned_data:
                    metadata[field_name] = cleaned_data[field_name]
            cleaned_data['metadata'] = metadata

        return cleaned_data


class OrganizationUpdateForm(OrganizationCreateForm):
    """Form for updating an existing organization. Organization Type is displayed but read-only."""

    # Override organization_type to show it as a Select (read-only) instead of HiddenInput
    organization_type = forms.ModelChoiceField(
        queryset=OrganizationType.objects.filter(is_active=True),
        widget=Select(attrs={
            'class': 'form-control'
        }),
        required=False  # Not required because we use hidden_organization_type for submission
    )

    # Define a hidden field to hold the value of the organization type when submitted.
    # Disabled fields don't submit, so we need this hidden field.
    hidden_organization_type = forms.ModelChoiceField(
        queryset=OrganizationType.objects.filter(is_active=True),
        widget=HiddenInput(),
        required=True
    )

    class Meta(OrganizationCreateForm.Meta):
        # We need to include the new hidden field in the fields list
        fields = OrganizationCreateForm.Meta.fields + ['hidden_organization_type']

    def __init__(self, *args, **kwargs):
        # Provide organization_type instance if not explicitly passed
        if 'instance' in kwargs and not kwargs.get('organization_type'):
            kwargs['organization_type'] = kwargs['instance'].organization_type

        super().__init__(*args, **kwargs)

        if self.instance and self.instance.state_province:
            current_state = self.instance.state_province

            self.fields['state_province'].initial = current_state
        # --- MODIFICATION END ---

        if self.instance and self.instance.pk:
            # Display organization type but make it read-only (disabled)
            # Get the current organization type
            current_org_type = self.instance.organization_type
            
            # Set the initial value to show the current organization type
            # For ModelChoiceField, we can set initial to the object or ID
            self.fields['organization_type'].initial = current_org_type
            self.fields['organization_type'].required = False  # Not required since disabled and we use hidden field
            
            # Ensure widget is properly configured with disabled state
            self.fields['organization_type'].widget.attrs.update({
                'class': 'form-control bg-gray-100 cursor-not-allowed opacity-75',
                'disabled': 'disabled'
            })
            
            # Ensure the widget choices include all organization types so the current one can be displayed
            # The choices are already set by the ModelChoiceField, but we need to make sure they're available
            
            # Set the hidden field's initial value to ensure the ID is submitted when form is saved
            # This hidden field will be used instead of the disabled field
            self.fields['hidden_organization_type'].initial = current_org_type

            # 4. We remove the original 'organization_type' from the form's data processing
            # since its value won't be submitted due to the 'disabled' attribute.
            # We keep it for display only.
            # self.fields['organization_type'].required = False # Not strictly necessary, but cleaner.

            # 5. Populate metadata fields if they exist
            if self.instance.metadata:
                for key, value in self.instance.metadata.items():
                    if key in self.fields:
                        self.fields[key].initial = value
    
    def clean(self):
        """
        Override clean to handle hidden_organization_type for disabled organization_type field.
        """
        cleaned_data = super().clean()
        
        # Handle hidden_organization_type - copy its value to organization_type for form processing
        if 'hidden_organization_type' in cleaned_data and cleaned_data['hidden_organization_type']:
            cleaned_data['organization_type'] = cleaned_data['hidden_organization_type']
        
        return cleaned_data

