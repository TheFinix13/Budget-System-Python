# Template structure: superuser vs org user

Templates are split by **audience** so it’s clear what is for super users (system/super admins) and what is for **organization users** (staff who belong to one or more orgs, e.g. Upperlink).

---

## Organizations app

Under `templates/organizations/` there are two subfolders:

### `organizations/superuser/`

Used when the viewer is a **system admin** or **super admin** (create orgs, see all orgs or their own orgs, manage orgs).

| Template | Purpose |
|----------|---------|
| `home.html` | Superuser dashboard at `/`: “Dashboard Overview”, switch/choose organization, summary cards and recent departments/members for the selected org. |
| `organization_list.html` | List all organizations (or accessible orgs for super admin). Search, filters, pagination. |
| `organization_detail.html` | Full org details: basic info, contact, fiscal year, departments, members, edit/delete. |
| `organization_create_type_selection.html` | Step 1: choose organization type. |
| `organization_create.html` | Step 2: create organization form. |
| `organization_update.html` | Edit organization. |
| `organization_delete.html` | Confirm and delete organization. |

**Views that use these:** `home_dashboard` (for `home.html`), `organization_list`, `organization_detail`, `organization_create_type_selection`, `organization_create`, `organization_update`, `organization_delete`.

---

### `organizations/staff/`

Used when the viewer is an **org user** (staff who belong to exactly one organization, e.g. Upperlink). They only see **their** org’s details, no list of other orgs.

| Template | Purpose |
|----------|---------|
| `organization_home.html` | “Your organization”: single-org view with name, contact, email domain, departments count, members count, fiscal year, recent departments/members. No create/edit/delete. |

**View that uses it:** `organization_home_by_slug` (URL: `/org/<slug>/`, e.g. `/org/gifted-hands/`).

- Each organization has a **unique URL** by slug (e.g. Gifted Hands → `/org/gifted-hands/`, Access Bank → `/org/access-bank/`). Users cannot access another org’s view by changing the URL; the view checks membership.
- System/super admins who open `/org/<slug>/` are **redirected** to the superuser dashboard (`/`).
- Staff with **one** org land on their org’s URL after login and see this page when they click the org nav link (labeled with the org name, e.g. “Gifted Hands”).
- Staff with **multiple** orgs are redirected to the organization list.
- Legacy URLs `/dashboard/` and `/organizations/my-organization/` redirect single-org users to `/org/<slug>/`.

---

## Other apps

- **accounts/** – Shared: login, signup, verify-and-set-password, send-invitation. Used by both super users and org users.
- **departments/** – Currently one set of templates; can later be split into `departments/superuser/` and `departments/staff/` if org users get a different department experience.
- **base.html** – Shared layout. Nav link for “Organizations” is either “Organizations” (list) or the org name (“Upperlink”) → “Your organization”, depending on context (see `organizations.context_processors.organization_nav`).

The superuser dashboard (URL `/`) is rendered by `organizations/superuser/home.html`; the old `dashboard/` folder has been removed.

---

## Convention

- **Superuser** = system admin or super admin. Templates under `organizations/superuser/` (and any future `*/superuser/`) are for them.
- **Org user / staff** = user who is a member of one or more organizations but is not a system/super admin. Templates under `organizations/staff/` (and any future `*/staff/`) are for them.
- **Shared** = used by both (e.g. login, base). Keep these in the app folder without a `superuser/` or `staff/` subfolder.

When adding new organization-related pages, put them in:

- `organizations/superuser/` if only super users should see them (e.g. create org, delete org).
- `organizations/staff/` if only org users see them (e.g. “Your organization” home).
- `organizations/` (root) only for truly shared org templates, if any.
