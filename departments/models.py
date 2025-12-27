import uuid
from django.db import models
from django.contrib.auth.models import User
from organizations.models import Organization
from decimal import Decimal


class Department(models.Model):
    """Department model representing organizational departments with hierarchical structure."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='departments')
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, blank=True, help_text="Department code/abbreviation")
    parent_department = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='sub_departments')
    description = models.TextField(blank=True)
    budget_allocated = models.DecimalField(max_digits=15, decimal_places=2, default=Decimal('0.00'))
    is_active = models.BooleanField(default=True)
    is_administrative = models.BooleanField(default=False, help_text="Whether this is an administrative department")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_departments')
    
    class Meta:
        verbose_name = "Department"
        verbose_name_plural = "Departments"
        ordering = ['organization', 'name']
        indexes = [
            models.Index(fields=['organization', 'is_active']),
            models.Index(fields=['organization', 'name']),
            models.Index(fields=['is_administrative']),
        ]
        # Note: unique_together removed as code can be blank
    
    def __str__(self):
        org_info = f"{self.organization.name} ({self.organization.email})"
        if self.parent_department:
            return f"{org_info} - {self.parent_department.name} > {self.name}"
        return f"{org_info} - {self.name}"
    
    @property
    def organization_email(self):
        """Return organization email for easy access"""
        return self.organization.email
    
    @property
    def created_by_username(self):
        """Return creator's username for easy identification"""
        if self.created_by:
            return self.created_by.username
        return None
    
    @property
    def created_by_email(self):
        """Return creator's email for easy identification"""
        if self.created_by:
            return self.created_by.email
        return None
