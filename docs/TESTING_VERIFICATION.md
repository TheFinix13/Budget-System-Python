# Testing the Verification & Sign-In Flow

This guide explains how to test the **organization creator verification** flow (email link → set password → sign in) and how to preview the **verification page** and **sign-in page** in real life.

---

## 1. See the verification email (without sending to a real inbox)

Use Django’s **console email backend** so the verification email is printed in the terminal instead of sent. You can then copy the link and open it in the browser.

### Enable console email

In `BudgetV3/settings.py`, set:

```python
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
```

(You can uncomment the existing line if it’s already there.)

### Run the server and create an organization

1. Start the server:
   ```bash
   python manage.py runserver
   ```

2. Sign in as a **superuser** (the one who can create organizations).

3. Go to **Home** → **Create Organization** (or `/organizations/create/`).

4. Complete the flow and use a **contact email** that does **not** already have a user (e.g. `fiyinfoluwa.akano@aun.edu.ng` or a new test address).

5. Submit the form. After the org is created, check the **terminal** where `runserver` is running. You should see something like:

   ```
   Content-Type: text/plain; charset="utf-8"
   ...
   Subject: Verify your account – Your Org Name
   ...
   Your organization "Your Org Name" has been set up in Budget System V3.
   Use the link below to verify your email and set your password.
   http://127.0.0.1:8000/accounts/verify-and-set-password/?token=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
   ```

6. **Copy the full verification URL** (the `http://127.0.0.1:8000/accounts/verify-and-set-password/?token=...` line) and open it in your browser.

7. You should see the **Set your password** page (verification page). Set a password and submit.

8. You’ll be redirected to the **sign-in page** with a success message. Sign in with the same email and the password you just set.

That way you can see:

- How the **verification page** looks (set password, confirm, activate).
- How the **sign-in page** looks and that login works after verification.

---

## 2. Send the verification email to a real address (e.g. fiyinfoluwa.akano@aun.edu.ng)

To actually receive the email at an address like `fiyinfoluwa.akano@aun.edu.ng`:

1. **Do not** use `EMAIL_BACKEND = '...console.EmailBackend'`. Remove or comment it out so Django uses the default SMTP backend.

2. Configure SMTP in `settings.py`. Example for Gmail (use an App Password, not your normal password):

   ```python
   EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
   EMAIL_HOST = 'smtp.gmail.com'
   EMAIL_PORT = 587
   EMAIL_USE_TLS = True
   EMAIL_HOST_USER = 'your-email@gmail.com'
   EMAIL_HOST_PASSWORD = 'your-app-password'
   DEFAULT_FROM_EMAIL = 'noreply@yourdomain.com'  # or same as EMAIL_HOST_USER
   ```

   For other providers (SendGrid, Mailgun, etc.), use their host/port and credentials.

3. Create an organization as a superuser with **contact email** = `fiyinfoluwa.akano@aun.edu.ng` (and ensure that email doesn’t already have a user, or use a different new email).

4. Check that inbox for the verification email. Open the link to see the verification page and complete set-password → sign-in.

---

## 3. Sending verification emails to existing org admins

If org-contact users already exist in the DB (e.g. created when a super user created the org) but never received a verification email, you can send one now:

**By email list:**
```bash
python manage.py send_verification_emails --emails "fiyin.akano@giftedhands.com,fiyin.akano@accessbankplc.com,fiyinfoluwa.akano@aun.edu.ng"
```

**To all org admins (profile role ORG_ADMIN; skips SUPER_ADMIN):**
```bash
python manage.py send_verification_emails --org-admins
```

**Dry run (no tokens created, no emails sent):**
```bash
python manage.py send_verification_emails --org-admins --dry-run
```

With the console email backend, the verification link is printed in the terminal. The link goes to the **complete-your-account** page where the user sets username, full name, password, and role in the organization; the page also shows the organization name.

---

## 4. Quick checklist

| Step | What to do |
|------|------------|
| 1 | Enable `console.EmailBackend` (or configure real SMTP). |
| 2 | Sign in as superuser, create an org with a **new** contact email. |
| 3 | Get the verification link (from terminal or from the real email). |
| 4 | Open the link → see **verification page** → set password → submit. |
| 5 | See redirect to **sign-in page** → sign in with that email and new password. |
| 6 | Confirm you land in the app (e.g. home/dashboard) and that the account is for that org. |

---

## 5. Notes for “Upperlink”-style usage

- **Email domain**: The org’s `email_domain` (e.g. `upperlinkllc.com`) is used so only staff whose email matches that domain can be invited/validated for that org.
- **Contact email**: The contact email you enter when creating the org is the one that receives the verification link (org creator / first admin). Other staff (devs, accounting, HR, etc.) will use the **invitation** flow (separate; to be wired later).
- **Your organization view**: When a user belongs to **one** organization (e.g. Upperlink), the app shows a **“Your organization”** view with only that org’s details (no list of other orgs): the nav link is labeled with the org name (e.g. "Upperlink") and goes to `/organizations/my-organization/`, which shows only that org's info (name, contact email, staff email domain, departments, members, fiscal year). Different roles (org admin, dept admin, user) will later get different features on top of this; the verification and sign-in flow is the same for all.
