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

## Organization home page (staff / org admin view) updates

**Context:** When an org admin (e.g. Gifted HANDS) logs in, they see the organization home page (`templates/organizations/staff/organization_home.html`). It should look and behave like an **org admin view**, not like the superuser view.

**Planned updates (to implement when prioritised):**

1. **Remove switch organization modal** – As an organization user you can’t switch orgs; remove the organization switcher modal and any “Choose organization” / “Switch organization” UI from this page and from the base template when the user is a single-org staff (org admin view).

2. **Remove superuser-only content** – Strip anything that is only relevant to super users (e.g. “Create organization”, org creator details, or other superuser-only controls) from the org home page so it’s purely an org admin view.

3. **Recent departments card** – Remove the “created date” (or “Created … ago”) under each department in the recent departments card.

4. **Remove “Created” card** – Remove the fourth summary card that shows “Created” (e.g. org created date). Keep Departments, Members, and Fiscal year (and Contact if desired).

5. **Recent members** – Do not show the org creator’s email (or org contact email) in the recent members list, or filter it out so org admins don’t see it there if that’s the desired behaviour.

6. **Rename sections** – Change “Recent departments” and “Recent members” to clearer labels (e.g. “Departments”, “Team” / “Members”, or whatever fits the redesign).

7. **Redesign and colour** – Redesign the organization home template and overall look; consider a different colour shading for the entire page so the org admin experience is visually distinct from the superuser dashboard.
