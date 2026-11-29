**First access.** Open Nuvio from the store: that address is the account dashboard, and the same address is the **Backend URL** to give each Nuvio app; supported apps read the rest from `/.well-known/nuvio`, and other builds embed the URL and a key at build time (see the project's docs). Create your account in the dashboard, or in the app. E-mail confirmation is off, so there is no mail to wait for.

**HTTPS is required.** The apps only accept a backend with a certificate they trust, so use the tailnet address (the one the store opens), not the local `http` port. Apps outside the tailnet cannot reach it unless they join it.

**Sign-ups are open** to whoever can reach the address. On a tailnet that is only your devices; do not expose this address to the internet.

**What runs.** Ten containers, one project (a Supabase stack): the gateway, the account dashboard, the API gateway (Kong), auth, the REST API, file storage, the image proxy, edge functions (TV sign-in, account deletion), the database and a setup unit. The setup unit applies the project's database updates and uploads the avatar catalog each time it starts; it is safe to repeat.

**Not included:** Studio (a database admin screen) and Realtime. Add them later if an app asks.

**Updates.** The images are pinned; the project publishes no versions, so the dashboard is pinned by digest. A new release of the project's files comes with a new version of this app.

**Backup** stops the stack, so it takes a few seconds of downtime. The data is the database folder and the storage folder under the app's volumes.

**Mail.** Password-reset e-mail does not work: no mail server is configured, as in the project's own self-hosted setup.

**Database admin.** An install option adds pgweb, a web page to read the database, behind a user (`nuvio`) and a password (the `nuvio-pgweb-password` secret, in Podman), on its own tailnet address. It is read-only on purpose.
