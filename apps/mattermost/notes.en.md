**First access: create your account right away.** The first account that signs up becomes the system administrator; until it exists, anyone who reaches the address can claim the server. Then create the team and invite people.

**The address matters**: `MM_SERVICESETTINGS_SITEURL` in the app's variables must be the one you type in the browser (the tailnet one by default); the mobile apps and the e-mail links use it.

**Which edition**: by default the `enterprise-edition` image, which is what the project's compose uses and runs with the open-source features and no license. The custom install can choose the `team-edition` image, with only the open-source code. The choice is kept.

**Calls** (voice and video) need extra ports that are not opened here, so they work only where the plugin's relay can be reached. **E-mail** is off until you set an SMTP server in the system console.

**Your data** is in PostgreSQL and in the `data` folder (files), plus the configuration and plugins. The panel's backup stops the app and copies everything.
