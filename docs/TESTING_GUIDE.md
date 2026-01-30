# Testing Guide - Organizations Module

## Current Status
✅ All code is ready for testing
✅ Models, views, forms, templates, and URLs are implemented
✅ Dependencies are defined in requirements.txt

## Quick Start Testing

### Step 1: Install Dependencies
```bash
# Create virtual environment (if not already created)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Setup Database
```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Populate organization types
python manage.py populate_organization_types
```

### Step 3: Create Superuser
```bash
python manage.py createsuperuser
# Follow prompts to create admin user
```

### Step 4: Run Server
```bash
python manage.py runserver
```

### Step 5: Test the Application
1. Open browser: `http://127.0.0.1:8000/`
2. Login with superuser credentials
3. You should see the organizations list page

## Testing Checklist
  
### ✅ Organization Type Selection
- [ ] Go to "Create Organization"
- [ ] See list of organization types
- [ ] Select an organization type
- [ ] Proceed to organization creation form

### ✅ Organization Creation
- [ ] Fill in organization details
- [ ] See organization type specific fields (if any)
- [ ] Submit the form
- [ ] Verify organization is created
- [ ] Verify default departments are created
- [ ] Verify you become organization administrator

### ✅ Organization List
- [ ] See list of organizations
- [ ] Use search functionality
- [ ] Filter by organization type
- [ ] Pagination works (if more than 10 organizations)

### ✅ Organization Detail
- [ ] View organization details
- [ ] See organization information
- [ ] See departments list
- [ ] See members list
- [ ] See your role in the organization

### ✅ Organization Update
- [ ] Click "Edit Organization"
- [ ] Update organization details
- [ ] Save changes
- [ ] Verify changes are saved

### ✅ Organization Delete (Super Admin Only)
- [ ] As super admin, delete an organization
- [ ] Verify organization is deactivated (soft delete)

### ✅ Permissions
- [ ] Create organization as regular user
- [ ] Verify user becomes org admin
- [ ] Try to edit organization you don't own (should fail)
- [ ] Try to delete organization as non-super admin (should fail)

## Expected Behavior

### When Creating an Organization:
1. User selects organization type
2. System loads organization creation form with:
   - Basic information fields
   - Contact information
   - Address
   - Fiscal year settings (pre-filled from template)
   - Organization type specific fields (if any)
3. User submits form
4. System creates:
   - Organization record
   - Default departments (based on organization type)
   - Organization membership (user becomes ORG_ADMIN)
   - Updates user profile (primary organization, role)
5. User is redirected to organization detail page

### Default Departments Created:
- **Private Company**: Finance, Human Resources, Operations, Sales, Marketing, IT
- **Bank**: Retail Banking, Commercial Banking, Investment Banking, Risk Management, Compliance, Operations
- **Government**: Administration, Public Works, Public Safety, Health & Human Services, Planning & Development, Finance
- **School**: Administration, Academic Affairs, Student Services, Facilities, Athletics, Library
- **Clinic**: Administration, Medical Services, Nursing, Pharmacy, Laboratory, Billing
- **Non-Profit**: Administration, Programs, Development/Fundraising, Marketing, Volunteer Coordination, Finance

### Administrative Departments:
Departments with names containing "Administration", "Admin", "Finance", or "Finance & Accounting" are automatically marked as administrative departments.

## Common Issues and Solutions

### Issue: "No organization types found"
**Solution**: Run `python manage.py populate_organization_types`

### Issue: "Template not found"
**Solution**: Check that templates are in the correct location: `templates/organizations/`

### Issue: "Module not found"
**Solution**: 
1. Activate virtual environment
2. Install dependencies: `pip install -r requirements.txt`

### Issue: "Migration errors"
**Solution**:
1. Check that all apps are in INSTALLED_APPS
2. Delete migrations folder (if needed)
3. Run `python manage.py makemigrations` again
4. Run `python manage.py migrate`

### Issue: "Permission denied"
**Solution**: 
1. Make sure you're logged in
2. Check user permissions
3. Super admin has full access
4. Organization admin can manage their organizations

## Test Data Suggestions

### Create Test Organizations:
1. **Private Company**
   - Name: "Acme Corporation"
   - Registration: "REG-12345"
   - Type: Private Company

2. **School**
   - Name: "Springfield High School"
   - Registration: "SCH-67890"
   - Type: School/Educational Institution

3. **Non-Profit**
   - Name: "Helping Hands Foundation"
   - Registration: "NPO-11111"
   - Type: Non-Profit Organization

## API Endpoints

### Organization List
- URL: `/organizations/`
- Method: GET
- Authentication: Required
- Permissions: View own organizations (or all if super admin)

### Create Organization (Step 1)
- URL: `/organizations/create/`
- Method: GET, POST
- Authentication: Required

### Create Organization (Step 2)
- URL: `/organizations/create/<org_type_id>/`
- Method: GET, POST
- Authentication: Required

### Organization Detail
- URL: `/organizations/<org_id>/`
- Method: GET
- Authentication: Required
- Permissions: Must be member of organization

### Update Organization
- URL: `/organizations/<org_id>/update/`
- Method: GET, POST
- Authentication: Required
- Permissions: Organization admin or super admin

### Delete Organization
- URL: `/organizations/<org_id>/delete/`
- Method: GET, POST
- Authentication: Required
- Permissions: Super admin only

## Next Steps After Testing

Once organizations module is tested and working:
1. ✅ Verify all CRUD operations
2. ✅ Test permissions and access control
3. ✅ Verify default departments creation
4. ✅ Test organization type specific fields
5. → Move on to implementing departments module

