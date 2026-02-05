# Future features (not yet implemented)

Notes for flows and features to build later.

---

## Create organization via signup link (self-service org creation)

**Current behaviour:** Only a **super user** can create organizations (from the superuser UI). The super user enters a contact email; that contact receives a verification link to complete their profile and sign in as the first org admin.

**Future feature:** A second flow where **someone can create an organization by themselves** via a link sent to their email:
Note: Only the SuperUser can do this as well

- A link is sent to an email (e.g. “Create your organization”).
- That person opens the link and lands on a **signup page**.
- On that page they fill in **all the information** that is normally filled in when creating an organization in the superuser view (org name, type, registration number, contact email, address, departments, etc.).
- Submitting the form creates both the organization and their user account; they become the first org admin and can sign in.

**Note:** Organizations can and should only be created either (1) by a super user in the app, or (2) by this self-service flow via the signup link. This doc is a reminder to implement (2) when prioritised.

---

~~Immediate for Tomorrow~~
## Organization home page (staff / org admin view) updates — DONE

**Context:** When an org admin (e.g. Gifted HANDS) logs in, they see the organization home page (`templates/organizations/staff/organization_home.html`). It should look and behave like an **org admin view**, not like the superuser view.

**Implemented:**

1. **Switch organization modal** – This page does not include the org switcher; single-org staff use the nav link to “Your organization” only (no switch UI on this page).

2. **Superuser-only content** – Org home page has no “Create organization” or superuser-only controls; it’s purely an org admin view.

3. **Departments card** – No “created date” under each department; sections renamed to “Departments” and “Team”.

4. **Summary cards** – Kept Departments, Members, Fiscal year, and Contact (no “Created” card).

5. **Team list** – Org creator’s email is hidden in the Team list (email line not shown when `membership.role == 'ORG_CREATOR'`).

6. **Section names** – “Recent departments” → “Departments”; “Recent members” → “Team”.

7. **Redesign and colour** – Teal/slate theme applied: page background `bg-slate-100/90`, cards with `border-slate-200`, teal accents (`text-teal-600`, `bg-teal-50`, etc.) so the org admin view is visually distinct from the superuser dashboard.

**How to see the difference**

- **Org staff view (distinct look):** Log in as a user who is **not** a system/super admin and who belongs to **exactly one** organization (e.g. an org admin created via the verification email). In the nav you’ll see your **organization’s name** (e.g. “Gifted Hands”) instead of “Organizations”. Click that (or the org icon). You’ll land on `/org/<slug>/` (e.g. `/org/gifted-hands/`) and see the **staff** page: teal/slate background, “Your organization”, “Departments” and “Members” sections, no Edit/Delete, no switch-org modal or button, no creator email in the Team list.
- **Superuser view:** Log in as a **system or super admin**. You’ll see **“Organizations”** in the nav (not an org name). Click it to see the list, then click an org to see the **superuser** detail page: gray/blue styling, Edit/Delete, “Departments” / “Members”, creator info, etc. System/super admins are **never** shown the staff organization page; they are always redirected to the list.

**If the staff page still looks like the superuser page:** You are likely logged in as a system or super admin. The staff (teal/slate) page is only shown to non–superuser users with exactly one organization. Use an org-admin or regular-org user account (e.g. one created via the verification link) to see the staff view.

**Switch-org modal:** The “Switch Organization” / “Choose Organization” modal and buttons are now hidden on the dashboard and department list when you have a single organization (`user_has_single_org`); instead you see a “View [Org name]” link to your organization page.

The staff template is `templates/organizations/staff/organization_home.html`; the superuser detail is `templates/organizations/superuser/organization_detail.html`.
