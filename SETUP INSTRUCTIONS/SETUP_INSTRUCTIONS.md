# Setup Instructions for Budget System V3

## Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

## Setup Steps

### 1. Create Virtual Environment (Recommended)
```bash
cd /Users/the2finix/PycharmProjects/BudgetV3
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Create Database Migrations
```bash
python manage.py makemigrations
```

### 4. Apply Migrations
```bash
python manage.py migrate
```

### 5. Populate Organization Types
```bash
python manage.py populate_organization_types
```

### 6. Create Superuser
```bash
python manage.py createsuperuser
```
Follow the prompts to create an admin user.

### 7. Run Development Server
```bash
python manage.py runserver
```

The server will start at `http://127.0.0.1:8000/`

## Testing the Organizations Module

### 1. Access the Application
- Open your browser and go to: `http://127.0.0.1:8000/`
- You'll be redirected to the admin login if not authenticated
- Login with your superuser credentials

### 2. Create an Organization
- After logging in, you'll be redirected to the organizations list
- Click "Create Organization" button
- Select an organization type (e.g., "Private Company")
- Fill in the organization details
- Submit the form

### 3. Verify Organization Creation
- Check that the organization appears in the list
- View the organization details
- Verify that default departments were created
- Check that you're listed as an organization administrator

### 4. Test Organization Management
- Try updating the organization
- Test the search and filter functionality
- Verify permissions (try accessing as different user types)

## Accessing Django Admin
- Go to: `http://127.0.0.1:8000/admin/`
- Login with superuser credentials
- You can manage:
  - Organizations
  - Organization Types
  - User Profiles
  - Organization Memberships
  - Departments

## Troubleshooting

### Issue: ModuleNotFoundError
**Solution**: Make sure you've activated your virtual environment and installed dependencies:
```bash
source venv/bin/activate
pip install -r requirements.txt
```

### Issue: Migration Errors
**Solution**: Make sure all apps are in INSTALLED_APPS in settings.py:
- accounts
- organizations
- departments

### Issue: No Organization Types
**Solution**: Run the management command:
```bash
python manage.py populate_organization_types
```

### Issue: Template Not Found
**Solution**: Make sure templates directory is in the correct location and TEMPLATES setting includes the templates directory.

## Next Steps
After testing the organizations module:
1. Verify all CRUD operations work
2. Test permissions and access control
3. Verify default departments are created
4. Test organization type specific fields
5. Move on to implementing the departments module

