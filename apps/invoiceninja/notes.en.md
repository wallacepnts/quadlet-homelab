**First access: the account is already made.** The first start creates it from `IN_USER_EMAIL` (default `admin@example.com`) and the password in the panel's *Credentials*; sign in with them and change both in the app's settings. To use another e-mail, change `IN_USER_EMAIL` in the app's variables **before the first start**.

**The address matters**: `APP_URL` in the app's variables must be the one you type in the browser (the tailnet one by default), since the links of invoices and of the client portal are built from it.

**E-mail only goes to the log by default** (`MAIL_MAILER=log`): to send invoices for real, set `MAIL_MAILER=smtp` and your server's data in the app's variables and restart.

**The stack**: nginx in front of the app (PHP-FPM, the queue workers and the scheduler in one container), MySQL and Redis, as the project's compose ships it. PDFs are made by a headless Chrome in the app container, which is why it uses about 650 MB. A browser (not a script) is the normal client; for the API, a request needs the header `X-Requested-With: XMLHttpRequest`.

**Your data** is in MySQL and in the `storage` folder (logos, attachments and documents). The panel's backup stops the app and copies both.
