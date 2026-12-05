**First access: finish the installer right away.** The first screen (`/wp-admin/install.php`) is the installer, open to whoever reaches the address: choose the language, the site title and the administrator account before anyone else does. Then write posts, choose a theme and add plugins.

**The address**: WordPress keeps the site address in its database, set from the address you used in the installer, so run the installer from the tailnet address and not from the LAN one. HTTPS is handled by the tailnet, and the unit makes WordPress trust it.

**Updates** of the core, themes and plugins from inside WordPress write to the `html` folder, so they work, and the container image (WordPress and PHP) is updated from the panel. **E-mail** (password resets) needs an SMTP plugin: the container has no mail server.

**Your data** is in MySQL and in the `html` folder (the files, uploads, themes and plugins). The panel's backup stops the app and copies both.
