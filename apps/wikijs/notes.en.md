**First access: sign in with `admin@example.com` and the password `12345678`, and change it right away.** The app asks for a new password at that first login; until you do it, anyone who reaches the address can sign in as the administrator. Then change the e-mail under your profile, and create the rest of the accounts (or connect single sign-on) under *Administration*.

**This is Wiki.js 3**, a rewrite of the 2.x line: it needs PostgreSQL (there is no SQLite any more) and it is not a drop-in upgrade of a 2.x wiki. A page's uploads are kept in the database, so the panel's backup of the app (which stops it and copies the data) covers them.

**Email** (invitations, password resets) needs an SMTP server, set under *Administration → Mail*; without one, create the accounts yourself.
