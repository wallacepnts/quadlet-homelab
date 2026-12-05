**First access: create the database right away.** The first screen is the database manager: it asks for the **master password** (in the panel's *Credentials*), a database name and the administrator's e-mail and password. Choose the language and country, leave the demo data off, and wait: the first creation takes a few minutes. Until it is done, anyone who reaches the address can try the master password page.

**The master password** protects creating, backing up and deleting databases; it is in the file the app reads (`odoo.conf`, a secret) and is not the administrator's password. Keep it apart.

**Apps** (CRM, invoicing, inventory...) are installed from the *Apps* menu; custom or third-party modules go in the app's `addons` folder (restart the app after adding one).

**It needs PostgreSQL 16 or newer** (this install has 17), which is more than the image's own documentation says. **E-mail** needs an outgoing server set in the settings. **Your data** is in PostgreSQL (the databases) and in the `data` folder (the file store). The panel's backup stops the app and copies both.
