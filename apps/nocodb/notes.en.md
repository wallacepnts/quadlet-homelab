**First access: create your account right away.** The first account that signs up becomes the super administrator. Until it exists, anyone who reaches the address can claim the instance. Then you invite the rest of the team from *Team & Settings* (the members).

**Three ways to run it**, chosen at the custom install and kept (changing it later means moving the data, so the app refuses):
- *SQLite, one container* (the default, the first way the project's README shows): all the data is one file in the app's data folder.
- *PostgreSQL*: the README's second way, for more data or many users.
- *PostgreSQL, Redis and a worker*: the project's production compose, with the background jobs in their own container.

**The address matters**: `NC_SITE_URL` in the app's variables must be the one you type in the browser (the tailnet one by default), since the links of invitations, shared views and e-mails are built from it.

**It can also read a database that already exists** (PostgreSQL, MySQL, SQLite): add it as an external source in a base, and NocoDB shows it as it is, without moving the data into its own.

**Attachments** go to the data folder. The panel's backup stops the app and copies it (and the PostgreSQL folder, in the other modes).
