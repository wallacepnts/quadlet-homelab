**First access: the account is already made.** The first start creates it from `DEFAULT_ADMIN_EMAIL` (default `admin@example.com`) and the password in the panel's *Credentials*; sign in with them (the first sign-in asks you to accept the terms) and change both in your profile. To use another e-mail, change `DEFAULT_ADMIN_*` in the app's variables **before the first start**.

**The address matters**: `BASE_URL` in the app's variables must be the one you type in the browser (the tailnet one by default).

**The license** is the project's own "fair use" license, not an open-source one: free to use, with limits on what a company can offer others as a service. Read it before using Planka in a business.

**Your data** is in PostgreSQL and in the `data` folder (attachments, avatars, backgrounds). The panel's backup stops the app and copies both.
