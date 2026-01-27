from django.contrib import admin
from .models import Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'organization', 'code', 'parent_department', 'is_administrative', 'is_active']
    list_filter = ['organization', 'is_administrative', 'is_active']
    search_fields = ['name', 'code', 'organization__name']
