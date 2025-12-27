from django.contrib import admin
from .models import Organization, OrganizationType


@admin.register(OrganizationType)
class OrganizationTypeAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'is_active', 'created_at']
    list_filter = ['is_active', 'code']
    search_fields = ['name', 'code', 'description']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'code', 'description', 'is_active')
        }),
        ('Default Presets', {
            'fields': ('default_departments', 'default_budget_categories', 'required_fields', 'fiscal_year_template'),
            'description': 'These are the default settings applied when creating a new organization of this type.'
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display = ['name', 'organization_type', 'registration_number', 'email', 'is_active', 'created_at']
    list_filter = ['organization_type', 'is_active', 'country', 'created_at']
    search_fields = ['name', 'registration_number', 'email', 'city', 'country']
    readonly_fields = ['id', 'slug', 'created_at', 'updated_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('id', 'name', 'slug', 'organization_type', 'registration_number')
        }),
        ('Contact Information', {
            'fields': ('email', 'phone', 'address', 'city', 'state_province', 'country', 'postal_code')
        }),
        ('Fiscal Year Settings', {
            'fields': ('fiscal_year_start', 'fiscal_year_end', 'default_currency', 'timezone')
        }),
        ('Status', {
            'fields': ('is_active', 'created_by')
        }),
        ('Additional Information', {
            'fields': ('metadata',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def save_model(self, request, obj, form, change):
        if not change:  # Only set created_by on creation
            obj.created_by = request.user
        super().save_model(request, obj, form, change)
