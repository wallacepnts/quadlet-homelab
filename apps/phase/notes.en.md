**First access.** The first account you create is the owner of the organisation, so make it right after the install. Sign-up by password is on; turn it off (`ENABLE_PASSWORD_AUTH`, under Configure) only after an SSO provider is set up, or nobody can sign in.

**The address.** Open it by the tailnet address (https): the API only answers that name, and the sign-in cookie belongs to it, so the local `http` port will not sign in. The web app and the API share the name, the API under `/service`.

**Your keys.** Secrets are encrypted in the browser with keys derived from your account: write down the **recovery kit** Phase shows when you sign up. Without it, a forgotten password means the encrypted secrets cannot be read again. The server's own keys (`phase-secret-key`, `phase-server-secret`) are in the store's backup; keep them with it.

**CLI and SDKs.** Point them at this server (`PHASE_HOST` with the tailnet address) and use a service account token; the old service tokens no longer work.

**Updates.** The web app, the API and the worker move together on the project's releases; the store shows a new one and updates them. The database migrations run when the API starts.
