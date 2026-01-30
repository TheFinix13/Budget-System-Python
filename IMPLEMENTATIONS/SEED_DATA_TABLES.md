# Data Seed – Tables and Order

When the app starts, the database can be populated with sample data. Below are the **tables to seed** and the **order** they must be created in (because of foreign keys).

---

## 1. Tables to seed (current scope)

| # | Table (Django model) | App | Depends on | Notes |
|---|----------------------|-----|------------|--------|
| 1 | **auth_user** | Django | — | Users; needed as `created_by` and for memberships. |
| 2 | **organizations_organizationtype** | organizations | — | Org types (Private Company, Bank, etc.). Already has `populate_organization_types`. |
| 3 | **organizations_organization** | organizations | OrganizationType, User | Sample organizations; need a user for `created_by`. |
| 4 | **departments_department** | departments | Organization, User | Departments per organization; optional `created_by`. |
| 5 | **accounts_userprofile** | accounts | User | One per user; **created by signal** when User is created. Seed only updates e.g. `primary_organization`, `role`. |
| 6 | **accounts_organizationmembership** | accounts | User, Organization, (Department M2M) | Links users to orgs (and optionally to departments). |
| 7 | **accounts_userinvitation** | accounts | User, Organization?, Department? | Optional: sample pending invitations. |

---

## 2. Recommended seed order

1. **auth_user** – Create sample users first.
2. **organizations_organizationtype** – Run existing `populate_organization_types` (or make seed call it).
3. **organizations_organization** – Create orgs; set `organization_type_id` and `created_by_id`.
4. **departments_department** – Create departments per org; set `organization_id`, optional `created_by_id`, optional `parent_department_id` for hierarchy.
5. **accounts_userprofile** – Already created by signal; update `primary_organization`, `role` where needed.
6. **accounts_organizationmembership** – Create memberships (user + organization); optionally add departments to the M2M.
7. **accounts_userinvitation** – Optional: create a few invitations if desired.

---

## 3. Dependencies (quick reference)

- **Organization** → `OrganizationType`, `User` (created_by)
- **Department** → `Organization`, `User` (created_by), `Department` (parent, optional)
- **UserProfile** → `User` (auto via signal), `Organization` (primary_organization, optional)
- **OrganizationMembership** → `User`, `Organization`; M2M to `Department`
- **UserInvitation** → `User` (invited_by), optional `Organization`, optional `Department`

---

## 4. What we’ll add later

As the app grows, the same pattern applies: any new model that has FKs or M2M to the above gets added to this list and inserted in the correct order after its dependencies.
