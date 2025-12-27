from django import forms
from .models import Department

class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'code', 'parent_department', 'description', 'is_active', 'is_administrative']

        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg shadow-sm focus:ring-blue-500 focus:border-blue-500'
            }),
            'code': forms.TextInput(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg shadow-sm focus:ring-blue-500 focus:border-blue-500',
                'placeholder': 'e.g., HR, FIN, OPS'
            }),
            'parent_department': forms.Select(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg shadow-sm focus:ring-blue-500 focus:border-blue-500'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg shadow-sm focus:ring-blue-500 focus:border-blue-500',
                'rows': 4,
                'placeholder': 'Describe the department\'s purpose and responsibilities...'
            }),
            'is_administrative': forms.CheckboxInput(attrs={
                'class': 'h-5 w-5 text-blue-600 focus:ring-blue-500 border-gray-300 rounded'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'h-5 w-5 text-blue-600 focus:ring-blue-500 border-gray-300 rounded'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        organization = kwargs.pop('organization', None)
        exclude_department = kwargs.pop('exclude_department', None)
        super().__init__(*args, **kwargs)
        
        # Limit parent_department choices to departments within the organization
        if organization:
            queryset = Department.objects.filter(
                organization=organization,
                is_active=True
            ).order_by('name')
            
            # Exclude current department from parent choices (to prevent circular references)
            if exclude_department:
                queryset = queryset.exclude(pk=exclude_department.pk)
            
            self.fields['parent_department'].queryset = queryset
            self.fields['parent_department'].required = False
            self.fields['parent_department'].empty_label = "None (Top-level department - can have sub-departments)"
        
        # Make optional fields not required
        self.fields['code'].required = False
        self.fields['description'].required = False
        
        # Auto-generate code for sub-departments if parent is selected and code is empty
        if self.instance and self.instance.pk:
            # Editing existing department
            if self.instance.parent_department and not self.instance.code:
                # Sub-department without code - suggest parent prefix
                parent_code = self.instance.parent_department.code or ''
                if parent_code:
                    self.fields['code'].widget.attrs['placeholder'] = f'e.g., {parent_code}_SUBDEPT'
        else:
            # Creating new department - handle parent code prefix via JavaScript or form clean
            pass
    #
    # def __init__(self, *args, organization=None, **kwargs):
    #     super().__init__(*args, **kwargs)
    #     self.organization = organization
    #
    #     # Limit parent_department choices to departments within the active organization
    #     if self.organization:
    #         self.fields['parent_department'].queryset = Department.objects.filter(
    #             organization=self.organization,
    #             is_active=True
    #         ).exclude(pk=self.instance.pk).order_by('name')
    #
    #     # Ensure optional fields are not strictly required by the form
    #     self.fields['code'].required = False
    #     self.fields['description'].required = False
    #     self.fields['parent_department'].required = False