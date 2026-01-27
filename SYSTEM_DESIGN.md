# Budget System V3 - System Design Document

## Overview
Budget System V3 is a comprehensive budget tracking application designed for organizations of various types. The system supports multiple organization types, hierarchical department structures, and role-based access control.

---

## 1. Organization Types & Setup Requirements

### 1.1 Organization Types

#### **Private Company**
- **Required Fields:**
  - Company Registration Number
  - Tax ID (EIN/SSN)
  - Business License Number
  - Industry Classification
  - Legal Entity Type (LLC, Corporation, Partnership, etc.)
  
- **Default Presets:**
  - Departments: Finance, HR, Operations, Sales, Marketing, IT
  - Budget Categories: Payroll, Operations, Marketing, R&D, Capital Expenditure
  - Fiscal Year: Calendar Year (Jan-Dec) or Custom
  - Currency: USD (configurable)

#### **Bank/Financial Institution**
- **Required Fields:**
  - Banking License Number
  - Regulatory Body Registration
  - FDIC/NCUA Number (if applicable)
  - Risk Management Compliance Certification
  
- **Default Presets:**
  - Departments: Retail Banking, Commercial Banking, Investment Banking, Risk Management, Compliance, Operations
  - Budget Categories: Loan Loss Reserves, Regulatory Compliance, Technology Infrastructure, Personnel, Marketing
  - Fiscal Year: Calendar Year
  - Reporting Requirements: Monthly regulatory reports

#### **Governmental Body**
- **Required Fields:**
  - Government Entity ID
  - Jurisdiction Level (Federal, State, Local)
  - Budget Authority Code
  - Fiscal Year Start/End Dates
  
- **Default Presets:**
  - Departments: Administration, Public Works, Public Safety, Health & Human Services, Planning & Development
  - Budget Categories: Personnel Services, Operating Expenses, Capital Outlay, Debt Service, Grants
  - Fiscal Year: Usually July 1 - June 30 (varies by jurisdiction)
  - Reporting Requirements: Quarterly budget reports, Annual audits

#### **School/Educational Institution**
- **Required Fields:**
  - School District ID / Institution ID
  - Accreditation Number
  - Student Enrollment Count
  - Grade Levels Served
  
- **Default Presets:**
  - Departments: Administration, Academic Affairs, Student Services, Facilities, Athletics, Library
  - Budget Categories: Instruction, Support Services, Operations & Maintenance, Student Services, Capital Projects
  - Fiscal Year: July 1 - June 30 (typically)
  - Reporting Requirements: Annual budget, Per-pupil expenditure reports

#### **Clinic/Healthcare Facility**
- **Required Fields:**
  - Healthcare Facility License Number
  - Medicare/Medicaid Provider Number
  - Medical Specialty
  - Number of Beds (if applicable)
  
- **Default Presets:**
  - Departments: Administration, Medical Services, Nursing, Pharmacy, Laboratory, Billing
  - Budget Categories: Personnel, Medical Supplies, Equipment, Facilities, Insurance, Compliance
  - Fiscal Year: Calendar Year or July 1 - June 30
  - Reporting Requirements: Healthcare compliance reports, Insurance billing

#### **Non-Profit Organization**
- **Required Fields:**
  - 501(c) Tax-Exempt Status Number
  - EIN (Employer Identification Number)
  - Mission Statement
  - Board of Directors Information
  
- **Default Presets:**
  - Departments: Administration, Programs, Development/Fundraising, Marketing, Volunteer Coordination
  - Budget Categories: Program Expenses, Administrative Expenses, Fundraising Expenses, Capital Expenses
  - Fiscal Year: Calendar Year or Custom
  - Reporting Requirements: Form 990, Annual reports to donors

---

## 2. Database Schema Design

### 2.1 Core Models

#### **Organization Model**
```python
- id: UUID (Primary Key) - Auto-generated unique identifier
- organization_type: CharField - Type of organization (choices from predefined types)
- name: CharField - Organization name
- slug: SlugField - URL-friendly identifier
- registration_number: CharField - Unique registration/tax ID
- email: EmailField - Primary contact email
- phone: CharField - Primary contact phone
- address: TextField - Physical address
- city: CharField
- state/province: CharField
- country: CharField
- postal_code: CharField
- fiscal_year_start: DateField - Start date of fiscal year
- fiscal_year_end: DateField - End date of fiscal year
- default_currency: CharField - ISO currency code (default: USD)
- timezone: CharField - Organization timezone
- is_active: BooleanField - Whether organization is active
- created_at: DateTimeField - Creation timestamp
- updated_at: DateTimeField - Last update timestamp
- created_by: ForeignKey(User) - User who created the organization
- metadata: JSONField - Additional organization-specific data
```

#### **OrganizationType Model** (for presets)
```python
- id: AutoField
- name: CharField - Type name (e.g., "Private Company")
- code: CharField - Unique code (e.g., "PRIVATE_COMPANY")
- default_departments: JSONField - List of default department names
- default_budget_categories: JSONField - List of default budget categories
- required_fields: JSONField - List of required field names
- fiscal_year_template: JSONField - Default fiscal year settings
- is_active: BooleanField
```

#### **Department Model**
```python
- id: UUID (Primary Key)
- organization: ForeignKey(Organization) - Parent organization
- name: CharField - Department name
- code: CharField - Department code/abbreviation
- parent_department: ForeignKey('self', null=True) - For hierarchical departments
- description: TextField - Department description
- is_active: BooleanField
- is_administrative: BooleanField - Whether this is an admin department
- budget_allocated: DecimalField - Total budget allocated
- created_at: DateTimeField
- updated_at: DateTimeField
- created_by: ForeignKey(User)
```

#### **User Model** (Extended from Django's User)
```python
- Use Django's built-in User model with extensions:
  - Custom User Profile:
    - user: OneToOneField(User)
    - organization: ForeignKey(Organization, null=True) - Primary organization
    - role: CharField - User role (SUPER_ADMIN, ORG_ADMIN, DEPT_ADMIN, USER)
    - departments: ManyToManyField(Department) - Departments user has access to
    - phone: CharField
    - profile_picture: ImageField
    - is_verified: BooleanField - Email verification status
    - created_at: DateTimeField
```

#### **OrganizationMembership Model**
```python
- id: UUID
- user: ForeignKey(User)
- organization: ForeignKey(Organization)
- role: CharField - Role within this organization
- departments: ManyToManyField(Department)
- is_active: BooleanField
- joined_at: DateTimeField
- invited_by: ForeignKey(User, null=True)
```

---

## 3. Authentication & User Flow

### 3.1 Sign-Up Flow

**Recommended Approach: Two-Step Registration**

#### **Step 1: User Registration**
- User signs up with:
  - Email
  - Password
  - Full Name
  - Phone (optional)
  
- After email verification, user sees:
  - **Option A:** Create a new organization
  - **Option B:** Join an existing organization (via invitation)

#### **Step 2: Organization Setup (if creating new org)**
- User selects organization type
- System loads default presets for that type
- User fills required fields based on organization type
- User becomes the **Organization Administrator** automatically
- System creates default departments based on organization type
- User is redirected to organization dashboard

### 3.2 Sign-In Flow

**After Sign-In:**
1. If user belongs to **one organization**: Direct to organization dashboard
2. If user belongs to **multiple organizations**: Show organization selector
3. If user is **Super Admin**: Show super admin dashboard with organization management

### 3.3 Super Admin Access
- Super Admin can:
  - Create organizations directly
  - View all organizations
  - Manage organization settings
  - Assign organization administrators
  - View system-wide analytics

---

## 4. Frontend Flow & UI Structure

### 4.1 Landing Page
- **Public-facing page** with:
  - Product overview
  - Features
  - Sign Up / Sign In buttons
  - Pricing (if applicable)

### 4.2 Sign-In Page
- Email/Password login
- "Forgot Password" link
- "Sign Up" link
- Social login options (optional)

### 4.3 Organization Dashboard (Post-Login)

#### **Left Sidebar:**
- Organization logo/name
- Navigation menu:
  - Dashboard (Overview)
  - Departments (Folder view)
  - Budgets
  - Reports
  - Settings
  - Users & Roles

#### **Main Content Area:**

##### **Dashboard Tab:**
- Organization overview
- Budget summary (total allocated, spent, remaining)
- Recent activity
- Quick stats

##### **Departments Tab (Folder View):**
- **Default "Administrative" Folder** (with padlock icon 🔒):
  - Shows all administrative departments
  - Lists all administrator users by email
  - Only visible to organization admins and super admins
  - Contains:
    - List of admin users (email addresses)
    - List of admin departments
    - Admin-only settings
  
- **Other Department Folders:**
  - Each department appears as a folder
  - Click to expand and see:
    - Sub-departments (if hierarchical)
    - Budget allocation
    - Department members
    - Budget items/transactions
    - Reports

- **Folder Actions:**
  - Create new department
  - Edit department
  - Delete department (with restrictions)
  - Set department permissions

### 4.4 Department Folder Structure

```
📁 Administrative (🔒)
  ├── 👥 Administrators
  │   ├── admin@example.com (Owner)
  │   ├── finance.admin@example.com
  │   └── hr.admin@example.com
  ├── 📁 Admin Departments
  │   ├── Finance & Accounting
  │   ├── Human Resources
  │   └── IT & Infrastructure
  └── ⚙️ Settings

📁 Finance
  ├── 💰 Budget: $500,000
  ├── 👥 Members (5)
  ├── 📊 Reports
  └── 📝 Transactions

📁 Human Resources
  ├── 💰 Budget: $300,000
  ├── 👥 Members (3)
  ├── 📊 Reports
  └── 📝 Transactions

📁 Operations
  ├── 💰 Budget: $1,200,000
  ├── 👥 Members (12)
  ├── 📊 Reports
  └── 📝 Transactions
```

---

## 5. Administrator Capabilities

### 5.1 Super Administrator
- **System-Level Access:**
  - Create/manage all organizations
  - View system-wide analytics
  - Manage user accounts across all organizations
  - Configure system settings
  - Manage organization type presets
  - View audit logs
  - System maintenance tasks

### 5.2 Organization Administrator
- **Organization-Level Access:**
  - Manage organization settings
  - Create/edit/delete departments
  - Assign department administrators
  - Invite users to organization
  - Remove users from organization
  - Set user roles and permissions
  - View all organization budgets and reports
  - Approve/reject budget requests
  - Configure organization-level settings
  - Manage fiscal year settings
  - Export organization data
  - View organization audit logs

### 5.3 Department Administrator
- **Department-Level Access:**
  - Manage department settings
  - Create/edit/delete sub-departments (if allowed)
  - Invite users to department
  - Remove users from department
  - View department budget
  - Create/edit budget items
  - Submit budget requests
  - View department reports
  - Approve/reject department-level transactions (if permissions allow)

### 5.4 Regular User
- **Limited Access:**
  - View assigned departments
  - View budget information (read-only in most cases)
  - Submit expense requests
  - View personal transactions
  - View department reports (if permitted)

### 5.5 Permission Matrix

| Action | Super Admin | Org Admin | Dept Admin | User |
|--------|------------|-----------|------------|------|
| Create Organization | ✅ | ✅ | ❌ | ❌ |
| Edit Organization | ✅ | ✅ | ❌ | ❌ |
| Delete Organization | ✅ | ❌ | ❌ | ❌ |
| Create Department | ✅ | ✅ | ⚠️* | ❌ |
| Edit Department | ✅ | ✅ | ⚠️* | ❌ |
| Delete Department | ✅ | ✅ | ❌ | ❌ |
| Invite Users | ✅ | ✅ | ⚠️** | ❌ |
| Remove Users | ✅ | ✅ | ⚠️** | ❌ |
| View All Budgets | ✅ | ✅ | ❌ | ❌ |
| Edit Budget | ✅ | ✅ | ⚠️*** | ❌ |
| Approve Budget Requests | ✅ | ✅ | ⚠️*** | ❌ |
| View Reports | ✅ | ✅ | ⚠️*** | ⚠️*** |
| Export Data | ✅ | ✅ | ❌ | ❌ |

*Dept Admin can create/edit only sub-departments within their department
**Dept Admin can invite/remove users only within their department
***Based on specific permissions granted by Org Admin

---

## 6. Implementation Priority

### Phase 1: Core Foundation
1. User authentication system
2. Organization model and CRUD
3. Organization type presets
4. Basic organization dashboard
5. Super admin functionality

### Phase 2: Department Management
1. Department model and hierarchy
2. Department folder UI
3. Default administrative folder
4. Department permissions

### Phase 3: User Management
1. User roles and permissions
2. Organization membership
3. User invitation system
4. Role-based access control

### Phase 4: Budget Management
1. Budget allocation system
2. Budget tracking
3. Transaction recording
4. Budget reports

### Phase 5: Advanced Features
1. Budget approval workflow
2. Advanced reporting
3. Analytics dashboard
4. Export functionality
5. Audit logging

---

## 7. Technical Stack Recommendations

### Backend:
- **Framework:** Django 5.2+
- **Database:** PostgreSQL (recommended for production) / SQLite (development)
- **Authentication:** Django Authentication + JWT (for API) or Session-based
- **API:** Django REST Framework (if building API)
- **Task Queue:** Celery (for async tasks like email sending)

### Frontend:
- **Framework:** React/Vue.js (if SPA) or Django Templates (if server-rendered)
- **UI Library:** Material-UI, Tailwind CSS, or Bootstrap
- **State Management:** Redux/Vuex (if SPA)

### Additional:
- **File Storage:** AWS S3 or Django FileField (for development)
- **Email:** Django Email Backend (SMTP) or SendGrid/Mailgun
- **Caching:** Redis (recommended)
- **Monitoring:** Sentry (error tracking)

---

## 8. Security Considerations

1. **Data Isolation:** Ensure organizations can only access their own data
2. **Role-Based Access Control:** Implement proper permission checks
3. **Audit Logging:** Log all critical actions
4. **Password Security:** Enforce strong password policies
5. **Email Verification:** Require email verification for new accounts
6. **Two-Factor Authentication:** Optional 2FA for admin accounts
7. **API Security:** Use HTTPS, rate limiting, and proper authentication
8. **SQL Injection Prevention:** Use Django ORM (built-in protection)
9. **XSS Prevention:** Use Django template escaping
10. **CSRF Protection:** Django's built-in CSRF protection

---

## 9. Next Steps

1. Review and approve this design document
2. Set up Django project structure
3. Create database models
4. Implement authentication system
5. Build organization creation flow
6. Develop department management
7. Implement role-based access control
8. Create frontend UI components
9. Test and iterate

---

## Questions for Discussion

1. **Multi-tenancy:** Should organizations be completely isolated, or can users belong to multiple organizations?
   - **Recommendation:** Support multiple organizations per user with organization switching

2. **Department Hierarchy:** How deep should department nesting be allowed?
   - **Recommendation:** Up to 3-4 levels deep

3. **Budget Periods:** Should budgets be annual, quarterly, or both?
   - **Recommendation:** Support both, with annual as default

4. **Currency:** Should the system support multiple currencies per organization?
   - **Recommendation:** Start with single currency, add multi-currency later

5. **Reporting:** What types of reports are most important initially?
   - **Recommendation:** Budget vs Actual, Department Spending, Trend Analysis

