**First access.** There is no default account. A new install opens the admin setup page (`/admin/setup`): the first account you create there becomes the administrator. Do it right after the install, before anyone else reaches the address.

**The address.** The app builds its share links, invitations and sign-in callbacks from `AFFINE_SERVER_EXTERNAL_URL` (the tailnet address by default). Open it through that address; to publish docs outside your tailnet, point it at a public address (a Funnel or a tunnel) in the app's variables and restart.

**Three containers.** The server runs the database migration by itself before it starts (the official compose does it in a separate one-shot container), PostgreSQL with pgvector keeps the data and Redis keeps the queue and the cache. Docs and uploads live in the app's storage folder and in the database: the backup stops the app and copies both.

**Desktop and mobile apps** connect to your server by its address, under "Self-hosted" on the sign-in screen.
