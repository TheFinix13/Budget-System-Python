# Template structure: superuser vs org user

Templates are split by **audience** so it’s clear what is for super users (system/super admins) and what is for **organization users** (staff who belong to one or more orgs, e.g. Upperlink).

---

## Organizations app

Under `templates/organizations/` there are two subfolders:

### `organizations/superuser/`

Used when the viewer is a **system admin** or **super admin** (create orgs, see all orgs or their own orgs, manage orgs).

| Template | Purpose |
|----------|---------|
| `organization_list.html` | List all organizations (or accessible orgs for super admin). Search, filters, pagination. |
| `organization_detail.html` | Full org details: basic info, contact, fiscal year, departments, members, edit/delete. |
| `organization_create_type_selection.html` | Step 1: choose organization type. |
| `organization_create.html` | Step 2: create organization form. |
| `organization_update.html` | Edit organization. |
| `organization_delete.html` | Confirm and delete organization. |

**Views that use these:** `organization_list`, `organization_detail`, `organization_create_type_selection`, `organization_create`, `organization_update`, `organization_delete`.

---

### `organizations/staff/`

Used when the viewer is an **org user** (staff who belong to exactly one organization, e.g. Upperlink). They only see **their** org’s details, no list of other orgs.

| Template | Purpose |
|----------|---------|
| `organization_home.html` | “Your organization”: single-org view with name, contact, email domain, departments count, members count, fiscal year, recent departments/members. No create/edit/delete. |

**View that uses it:** `organization_home` (URL: `/organizations/my-organization/`).

- System/super admins are **redirected** from this URL to the list.
- Staff with **one** org see this page when they click the org nav link (labeled with the org name, e.g. “Upperlink”).
- Staff with **multiple** orgs are redirected to the list.

---

## Other apps

- **accounts/** – Shared: login, signup, verify-and-set-password, send-invitation. Used by both super users and org users.
- **dashboard/** – `home.html` is shared; content varies by role (org switcher for admins, single-org summary for staff).
- **departments/** – Currently one set of templates; can later be split into `departments/superuser/` and `departments/staff/` if org users get a different department experience.
- **base.html** – Shared layout. Nav link for “Organizations” is either “Organizations” (list) or the org name (“Upperlink”) → “Your organization”, depending on context (see `organizations.context_processors.organization_nav`).

---

## Convention

- **Superuser** = system admin or super admin. Templates under `organizations/superuser/` (and any future `*/superuser/`) are for them.
- **Org user / staff** = user who is a member of one or more organizations but is not a system/super admin. Templates under `organizations/staff/` (and any future `*/staff/`) are for them.
- **Shared** = used by both (e.g. login, base, dashboard home). Keep these in the app folder without a `superuser/` or `staff/` subfolder.

When adding new organization-related pages, put them in:

- `organizations/superuser/` if only super users should see them (e.g. create org, delete org).
- `organizations/staff/` if only org users see them (e.g. “Your organization” home).
- `organizations/` (root) only for truly shared org templates, if any.
