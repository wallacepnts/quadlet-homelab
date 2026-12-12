Open the page by the tailnet address and make the first account: it is the administrator. The mobile apps and the browser extension (server 1.9.10 or later) need the address at the root of a host, not under a path.

The project's own compose enables `KEPT_CORS_ALLOW_ALL`; it is off here (see `kept.env`). Turn on `KEPT_ALLOW_RESTORE=1` only while restoring a backup.
