# Roles Documentation - Budget System V3

This document describes all user roles in the Budget System V3 and their capabilities.

## Role Hierarchy

The system has four distinct roles, organized in a hierarchy:

1. **SUPER_ADMIN** - Super Administrator (Highest level)
2. **ORG_ADMIN** - Organization Administrator
3. **ORG_CREATOR** - Organization Creator
3. **DEPT_ADMIN** - Department Administrator
4. **USER** - Regular User (Lowest level)

---

## 1. SUPER_ADMIN (Super Administrator)

### Description
Super Administrators have full system-wide access and control. This role is typically assigned to system administrators, developers, or support staff who manage the entire platform.

### Capabilities

#### Organizations
- ✅ View all organizations in the system
- ✅ Create new organizations
- ✅ Edit any organization
- ✅ Delete/deactivate any organization
- ✅ Access all organization details
- ✅ Manage organization settings
- ✅ Switch between organizations

#### Departments
- ✅ View all departments across all organizations
- ✅ Create departments in any organization
- ✅ Edit any department
- ✅ Delete departments
- ✅ Access all department details

#### Users & Memberships
- ✅ View all users in the system
- ✅ Create user accounts
- ✅ Modify user roles (except changing other SUPER_ADMIN users)
- ✅ View and manage all organization memberships
- ✅ Assign roles to users in any organization
- ✅ Remove users from organizations

#### System Administration
- ✅ Access Django admin panel
- ✅ Configure organization types
- ✅ Manage system settings
- ✅ View system logs and audit trails
- ✅ Manage fiscal year templates
- ✅ Configure budget categories

### Restrictions
- ⚠️ Cannot change the role of other SUPER_ADMIN users (prevents privilege escalation)
- ⚠️ Should not modify core system data without understanding implications

### Typical Use Cases
- Initial system setup
- Troubleshooting issues
- User account recovery
- System-wide configuration changes
- Managing organization types and presets

---

### ORG_CREATOR (Organization Creator)

**Description:** A super administrator who created the organization. Has full organization management privileges (same as ORG_ADMIN).

**Privileges:**
- ✅ All ORG_ADMIN capabilities
- ✅ Full organization management
- ✅ Department creation and management
- ✅ User invitation and role assignment
- ✅ Budget management
- ✅ All organization settings

**Key Difference from ORG_ADMIN:**
- `ORG_CREATOR` = Super admin who created the organization
- `ORG_ADMIN` = Regular organization administrator (not a super admin)

**Display:** "Organization Creator (has ORG_ADMIN privileges)"

---

## When ORG_CREATOR is Assigned

1. **During Organization Creation:**
   - If the creator is a `SUPER_ADMIN` → Gets `ORG_CREATOR` role
   - If the creator is a regular user → Gets `ORG_ADMIN` role
   - The email owner (if different from creator) always gets `ORG_ADMIN` role

2. **Scenarios:**
   - **Super admin creates org with their own email:** Gets `ORG_CREATOR`
   - **Super admin creates org with different email:** Creator gets `ORG_CREATOR`, email owner gets `ORG_ADMIN`
---

## 2. ORG_ADMIN (Organization Administrator)

### Description
Organization Administrators have full control within their assigned organization(s). They manage their organization's departments, users, and budget configurations.

### Capabilities

#### Their Organization(s)
- ✅ View their organization details
- ✅ Edit their organization's information (name, contact info, fiscal year, etc.)
- ✅ Access all organization settings
- ✅ Manage organization members

#### Departments (within their organization)
- ✅ View all departments in their organization
- ✅ Create new departments
- ✅ Edit any department in their organization
- ✅ Delete departments in their organization
- ✅ Assign department administrators
- ✅ Manage department budgets
- ✅ Configure department settings

#### Users & Memberships (within their organization)
- ✅ View all members of their organization
- ✅ Invite users to join their organization
- ✅ Assign roles to users within their organization (ORG_ADMIN, DEPT_ADMIN, USER)
- ✅ Remove users from their organization
- ✅ Manage user-department associations
- ✅ Change user roles within the organization (cannot assign SUPER_ADMIN)

#### Budget Management
- ✅ View organization-wide budget reports
- ✅ Create and manage budget categories
- ✅ Approve budget requests
- ✅ Allocate budgets to departments
- ✅ View financial summaries

### Restrictions
- ❌ Cannot access other organizations
- ❌ Cannot create new organizations (unless also SUPER_ADMIN)
- ❌ Cannot delete the organization
- ❌ Cannot assign SUPER_ADMIN role to any user
- ❌ Cannot modify system-wide settings

### Typical Use Cases
- Managing an organization's structure and departments
- Inviting team members to the organization
- Setting up budget categories and allocations
- Approving department budget requests
- Viewing organization financial reports

---

## 3. DEPT_ADMIN (Department Administrator)

### Description
Department Administrators manage one or more specific departments within an organization. They have control over their assigned departments but not the entire organization.

### Capabilities

#### Their Assigned Department(s)
- ✅ View their department details
- ✅ Edit their department information
- ✅ Manage department members
- ✅ Create sub-departments (if allowed)
- ✅ View department budget and spending

#### Users & Memberships (within their department)
- ✅ View all members of their department(s)
- ✅ Invite users to join their department
- ✅ Remove users from their department
- ✅ Assign department roles (within their department only)

#### Budget Management (within their department)
- ✅ View department budget
- ✅ Submit budget requests to organization administrators
- ✅ Track department spending
- ✅ View department financial reports
- ✅ Manage department expense categories

### Restrictions
- ❌ Cannot access other departments (unless explicitly assigned)
- ❌ Cannot edit organization settings
- ❌ Cannot create new departments
- ❌ Cannot assign roles beyond USER level in their department
- ❌ Cannot approve their own budget requests (must go to ORG_ADMIN)
- ❌ Cannot allocate budgets to other departments
- ❌ Cannot view organization-wide financial data (only their department)

### Typical Use Cases
- Managing department staff and activities
- Tracking department expenses
- Submitting budget requests
- Viewing department financial reports
- Managing department-specific settings

---

## 4. USER (Regular User)

### Description
Regular Users have basic access to view and interact with data within their assigned departments and organization, but cannot make administrative changes.

### Capabilities

#### Their Assigned Department(s)
- ✅ View their department details
- ✅ View department members
- ✅ Access department budget information (read-only)
- ✅ View department reports

#### Budget & Expenses
- ✅ View their own expense entries
- ✅ Submit expense reports
- ✅ View budget information for their department (read-only)
- ✅ View their spending history

#### Personal
- ✅ Update their own profile information
- ✅ Change their password
- ✅ View their role and permissions

### Restrictions
- ❌ Cannot edit department information
- ❌ Cannot invite or remove users
- ❌ Cannot create or modify budgets
- ❌ Cannot approve expenses
- ❌ Cannot view organization-wide data (only their assigned departments)
- ❌ Cannot edit organization settings
- ❌ Cannot access other departments (unless assigned)

### Typical Use Cases
- Submitting expense reports
- Viewing personal spending history
- Accessing department information
- Collaborating with department members

---

## Role Assignment Flow

### When Creating an Organization
1. The user creating the organization becomes an **ORG_ADMIN** for that organization
2. The email address used for the organization is automatically registered as a user with **ORG_ADMIN** role
3. Both users (creator and email owner) receive organization membership with **ORG_ADMIN** role

### When Inviting Users
1. **ORG_ADMIN** can invite users and assign them **ORG_ADMIN**, **DEPT_ADMIN**, or **USER** roles
2. **DEPT_ADMIN** can invite users and assign them **USER** role within their department
3. New users receive invitation emails with registration links

### Role Promotion
- **USER** can be promoted to **DEPT_ADMIN** by **ORG_ADMIN**
- **DEPT_ADMIN** can be promoted to **ORG_ADMIN** by **ORG_ADMIN** or **SUPER_ADMIN**
- Only **SUPER_ADMIN** can create new **SUPER_ADMIN** users

---

## Permission Summary Matrix

| Action | SUPER_ADMIN | ORG_ADMIN | DEPT_ADMIN | USER |
|--------|-------------|-----------|------------|------|
| View all organizations | ✅ | ❌ | ❌ | ❌ |
| Create organization | ✅ | ❌* | ❌ | ❌ |
| Edit any organization | ✅ | Their org only | ❌ | ❌ |
| Delete organization | ✅ | ❌ | ❌ | ❌ |
| Create departments | ✅ | In their org | ❌ | ❌ |
| Edit departments | ✅ | In their org | Their dept(s) | ❌ |
| Delete departments | ✅ | In their org | ❌ | ❌ |
| Invite users | ✅ | To their org | To their dept | ❌ |
| Assign roles | ✅ | Up to ORG_ADMIN | Up to USER | ❌ |
| View all budgets | ✅ | Org-wide | Dept only | Personal |
| Approve budgets | ✅ | ✅ | ❌ | ❌ |
| Submit expenses | ✅ | ✅ | ✅ | ✅ |
| System configuration | ✅ | ❌ | ❌ | ❌ |

*Note: Regular authenticated users can create organizations, but they become ORG_ADMIN for that organization automatically.

---

## Best Practices

1. **Principle of Least Privilege**: Assign the minimum role necessary for users to perform their duties
2. **Regular Audits**: Periodically review user roles and memberships
3. **Separation of Duties**: Avoid assigning multiple high-level roles unless necessary
4. **Role Documentation**: Document why each user has their assigned role
5. **Access Reviews**: Regularly review and update organization memberships

---

## Role Management Commands

### Create Super Admin (via Django management command or Django admin)
```bash
python manage.py createsuperuser
# Then manually set UserProfile.role = 'SUPER_ADMIN'
```

### Fix Existing User Roles
```bash
python manage.py fix_user_roles
# Fixes admin user to SUPER_ADMIN and creates users for existing organizations
```

---

## Future Enhancements

- Role-based permissions framework for fine-grained control
- Custom role definitions per organization
- Role templates for quick setup
- Audit logging for role changes
- Temporary role assignments with expiration dates

