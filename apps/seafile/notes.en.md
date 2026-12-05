**First access: the account is already made.** The first start creates it from `INIT_SEAFILE_ADMIN_EMAIL` (default `admin@example.com`) and the password in the panel's *Credentials*; sign in with them and change both in your profile. To use another e-mail, change `INIT_SEAFILE_ADMIN_EMAIL` in the app's variables **before the first start**.

**The address matters**: `SEAFILE_SERVER_HOSTNAME` and `SEAFILE_SERVER_PROTOCOL` in the app's variables must be the ones you type in the browser (the tailnet one, `https`, by default), since the links of the upload and download servers and of the shares are built from them at the first start. The desktop and mobile clients take the same address.

**Without SeaDoc**: the collaborative documents (SeaDoc) are off, since the project's compose reaches them through a Caddy that the tailnet address does not have. Libraries, sync, sharing, WebDAV settings, history and the rest work.

**Version**: it stays on the 13.0 line, the one the project's documentation describes; 14.0 is a deliberate step (see the held versions in the docs).

**Your data** is in MariaDB and in the app's `data` folder (the file blocks, the configuration and the logs). The panel's backup stops the app and copies both.
