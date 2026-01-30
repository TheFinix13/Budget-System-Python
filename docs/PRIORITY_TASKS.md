# Priority Tasks – Order of Work

This document orders the main remaining tasks by **priority** so you can tackle them one by one. Order is based on **dependencies** (what must exist before the next) and **impact** (foundation first, then features).

---

## Priority order (highest first)

| Priority | Task | Why this order |
|----------|------|-----------------|
| **1** | **Sign-up for different user types** | Foundation. Invited users (org admin, dept admin, regular user) need a sign-up flow that applies the right role and org/department. Without it, you can’t properly test or use the rest. |
| **2** | **Different view styles for different users** | Once roles exist, enforce what each role **sees and can do** (nav, pages, permissions). Prevents wrong access and makes the app feel correct. |
| **3** | **Budgeting** | Core domain. Depends on orgs and departments (already there). Defines budgets per org/department/fiscal period. |
| **4** | **Expenditure** | Tracks spending; fits with budgeting. Build after (or alongside) budgeting so models and rules are clear. |
| **5** | **Seed data** | Easiest to do **last**. After budgeting and expenditure exist, the seed can create users, orgs, departments, memberships, and sample budgets/expenditures in one go. Doing it now would mean extending the seed again when you add new models. |

---

## 1. Sign-up for different user types (do first)

**Goal:** A sign-up experience that supports:

- **Invitation-based sign-up** – User follows invite link, signs up, and gets the role (and org/department) from the invitation.
- **Different “types”** – Same sign-up page, but outcome depends on invitation (e.g. org admin vs dept admin vs regular user).

**Why first:** You already have invitations and roles; sign-up should complete that loop so every user type can onboard correctly.

**Rough scope:**

- Sign-up page accepts token (e.g. `?token=...`); load invitation; prefill email/role; create user + profile + membership (and optionally link department).
- Optional: separate flows or messaging for “no invitation” (e.g. contact admin) vs “invalid/expired token.”

---

## 2. Different view styles for different users (do second)

**Goal:** UI and access depend on role:

- **Nav / menu** – What each role sees (e.g. “Organizations” only for admins, “Departments” scoped to their org).
- **Pages** – What each role can open (permissions; redirect or 403 if no access).
- **Styling** – Optional: different layout or emphasis per role (e.g. admin vs staff).

**Why second:** Needs users and roles (from sign-up). Once this is in place, budgeting and expenditure can assume “the right people see the right things.”

**Rough scope:**

- Central place for “what can this user do?” (e.g. decorators or mixins: `@role_required('ORG_ADMIN')`, or checks in views).
- Base template or context that exposes role / permissions so nav and links can be shown/hidden.
- Apply to existing org/department views, then reuse for budgeting/expenditure.

---

## 3. Budgeting (do third)

**Goal:** Define and manage budgets (e.g. per organization, department, fiscal year, category).

**Why third:** Builds on orgs and departments. View/permission layer from (2) will control who can create/edit budgets.

**Rough scope:**

- Models: e.g. `Budget` (org, department, fiscal period, category, amount).
- CRUD and list views; permission checks using the same role/view logic as (2).

---

## 4. Expenditure (do fourth)

**Goal:** Record and track spending (linked to budgets, orgs, departments).

**Why fourth:** Conceptually follows budgeting; may reference budget lines or categories. Doing budgeting first keeps the model clear.

**Rough scope:**

- Models: e.g. `Expenditure` (org, department, amount, date, category, optional link to budget).
- CRUD and list views; again reusing role/view rules from (2).

---

## 5. Seed data (do last)

**Goal:** One command (e.g. `manage.py seed_sample_data`) that populates:

- Users, organization types, organizations, departments, memberships, and (once they exist) sample budgets and expenditures.

**Why last:**  
- Avoids redoing the seed when you add budgeting/expenditure.  
- You’ll know the final set of models and validations.  
- Reference: `IMPLEMENTATIONS/SEED_DATA_TABLES.md`.

**Rough scope:**

- Single management command that runs in dependency order: users → org types → orgs → departments → profiles/memberships → (later) budgets/expenditures.
- Idempotent where possible (e.g. “create if not exists”) so it’s safe to run on app start or in dev.

---

## Summary

1. **Sign-up for different user types** – So every role can onboard.
2. **Different view styles for different users** – So the right people see and do the right things.
3. **Budgeting** – Core domain feature.
4. **Expenditure** – Works with budgeting.
5. **Seed data** – After the above, one full dataset for dev/demo.

You can implement in this order and extend the list as you add more features (e.g. reporting, approvals).
