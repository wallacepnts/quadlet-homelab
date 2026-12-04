**First access: register right away.** The first account that registers becomes the owner, and Firefly III then starts in single-user mode: nobody else can register (to add people, turn single-user mode off in the administration settings). Until yours exists, anyone who reaches the address can claim the instance.

**The cron container is part of it**: at 03:00 each day it calls the app so the recurring transactions, the automatic budgets, the bill reminders and the exchange rates run. Without it none of those happen.

**An API token** (for the Data Importer, apps or scripts) is made under *Options → Profile → OAuth*. If it fails with `Personal access client not found`, create that client once: `podman exec firefly-iii php artisan passport:client --personal --name="Personal" --provider=users`.

**Importing statements** is the job of the Data Importer, a separate app of the same project that is not installed here. **E-mail** (reports, bill reminders) needs `MAIL_*` lines in the app's variables.

**Two databases to choose from** in the custom install: MariaDB (what the project's compose uses, the default) or SQLite (one container fewer; the data is one file in the database folder). The backup of the panel stops the app and copies the folders.
