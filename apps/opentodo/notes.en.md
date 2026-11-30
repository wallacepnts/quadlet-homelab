**First access.** The first person to open OpenTodo makes the **owner** account, so do it right after the install. Sign-up stays closed: add people with an invitation link in Settings → People (or turn `OPENTODO_ALLOW_SIGNUP` on in the app's settings, under Configure).

**The address.** Open it by the tailnet address (https). The server is told that name as its base URL and refuses a browser request addressed to anything else, so the local `http` port will not sign in. Passkeys work for the same reason: they need that https address.

**Phones and calendar.** The iOS and Android apps and the browser extension ask for the server address: the same tailnet one, so the phone has to be on the tailnet. CalDAV, the MCP endpoint for AI assistants and web push are switches in Settings (or in the app's settings here).

**Backups.** The owner can schedule backups in Settings → Backups (to a folder, S3 and others). The store's own backup stops the app for the copy, like the others.

**Updates.** The image follows the project's releases; the store shows a new one and updates it.
