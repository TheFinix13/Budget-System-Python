from django.urls import path
from . import views

app_name = 'organizations'

urlpatterns = [
    # Your organization (single-org staff view; redirects from list when user has one org)
    path('my-organization/', views.organization_home, name='my_organization'),
    # List organizations
    path('', views.organization_list, name='list'),
    path('select/', views.select_active_organization, name='select_active'),
    
    # Create organization (two-step process)
    path('create/', views.organization_create_type_selection, name='create_type_selection'),
    path('create/<int:org_type_id>/', views.organization_create, name='create'),
    
    # Organization detail
    path('<uuid:org_id>/', views.organization_detail, name='detail'),
    
    # Update organization
    path('<uuid:org_id>/update/', views.organization_update, name='update'),
    
    # Delete organization
    path('<uuid:org_id>/delete/', views.organization_delete, name='delete'),
    
    # API endpoints
    path('api/type/<int:org_type_id>/', views.get_organization_type_info, name='api_type_info'),
    path('api/states/', views.get_states_for_country, name='api_states'),
]

