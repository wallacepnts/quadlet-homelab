**First access.** There is no default account: the first one you create becomes the administrator. Sign-up stays open to anyone who can reach the address, so create yours right after the install.

**Webhooks and OAuth.** The app builds its links from `AP_FRONTEND_URL` (the tailnet address by default). A service outside your tailnet cannot reach a webhook there: for that, point the address at a public one (a Funnel or a tunnel) in the app's variables and restart.

**Two ways to run it** (chosen at the install, and kept: changing it later means removing the app with its data and installing again).
- *One container, embedded database* (the default): the database (PGlite) and the queue are inside the container, and the data is a single folder. It takes about 1.5 GB right after the start and 2.5 GB once flows have run. It cannot scale out and moving to PostgreSQL later means starting over.
- *PostgreSQL and Redis in their own containers*, as the official compose: the app serves the interface and the API, one worker runs the flows (the compose runs five; one is enough for a small server), and PostgreSQL (with pgvector) and Redis keep the data and the queue. Plan for about 4 GB of RAM.

**Code in flows runs inside the container** (`AP_EXECUTION_MODE=UNSANDBOXED`), as in the official compose: only run flows and pieces you trust. A stop waits for the flows that are running, up to 12 minutes.
