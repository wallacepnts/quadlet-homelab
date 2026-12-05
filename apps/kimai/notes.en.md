**First access: the account is already made.** The first start creates it from `ADMINMAIL` (default `admin@example.com`) and the password in the panel's *Credentials*; sign in with them, go through the first-run wizard and change both in your profile. To use another e-mail, change `ADMINMAIL` in the app's variables **before the first start**. (With the linuxserver.io image, make the account with `console kimai:user:create <name> <e-mail> ROLE_SUPER_ADMIN` in the app's terminal.)

**The address matters**: `TRUSTED_HOSTS` is a regular expression of the host names Kimai answers to, and it refuses any other with a 400. It has the tailnet address; to open it by the LAN address too, add it, as `|192\.168\.1\.10`, and restart.

**Which image**: by default the project's own (`kimai/kimai2`). The custom install can choose the linuxserver.io one instead; the choice is kept, since the two keep their files differently.

**E-mail** (reports, password resets) goes nowhere by default (`MAILER_URL=null://localhost`): put an SMTP address in it to send.

**Your data** is in MySQL and in the `data` folder (invoices, exports), and plugins go in the `plugins` folder. The panel's backup stops the app and copies all of them.
