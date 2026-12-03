**First access: open the address and create the workspace right away.** The first screen creates the workspace and its owner; until it does, anyone who reaches the address can claim it. Then invite people by e-mail or share an invite link from *Settings → Members*.

**Invitations and password resets are sent by e-mail**, and the app has no mail server: set `MAIL_DRIVER`, `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD` and `MAIL_FROM_ADDRESS` in the app's variables. Without them, copy the invite link from the members page and send it yourself.

**The address matters**: `APP_URL` must be the one you type in the browser (the tailnet one by default), since the links in invitations are built from it.

**Uploads** (images and attachments) go to the storage folder, and the pages to PostgreSQL; Redis only holds the live-editing state and the queues. The panel's backup stops the app and copies the data.
