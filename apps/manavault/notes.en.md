**First access.** Sign in with the password the install printed (there is a single owner account, no user name). The first boot downloads the Scryfall catalog in the background: card search and imports work once it finishes, and Settings → Server logs tells you when.

**The address.** Open it by the tailnet address (https). The cookies are secure and live updates accept only the configured name, so the local `http` port will not sign in; to also use another address, list it in `MANAVAULT_ALLOWED_ORIGINS` (Configure).

**Changing the password.** Replace the `manavault-password` secret and restart: the hash is made at each start.

**The secret key.** `manavault-secret-key` encrypts sessions and the AI and cloud-backup credentials saved in the app; losing or changing it means entering those again. It is part of the store's backup.

**Backups.** The app can also schedule cloud backups (Google Drive, S3) in Settings. The store's own backup stops it for the copy of the folder.
