**First access.** There is no default account: the first one you create becomes the administrator. Sign-up stays open to anyone who can reach the address, so create yours right after the install.

**Webhooks and OAuth.** The app builds its links from `AP_FRONTEND_URL` (the tailnet address by default). A service outside your tailnet cannot reach a webhook there: for that, point the address at a public one (a Funnel or a tunnel) in the app's variables and restart.

**One container, embedded database.** This install uses the project's "hobbyist" mode: the database (PGlite) and the queue are inside the container, and the data is the single volume. It cannot scale out and moving to PostgreSQL later means starting over. It takes about 2 GB of RAM at rest.

**Code in flows runs inside the container** (`AP_EXECUTION_MODE=UNSANDBOXED`), as in the official compose: only run flows and pieces you trust. A stop waits for the flows that are running, up to 12 minutes.
