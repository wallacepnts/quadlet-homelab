**Outline signs in only through a single sign-on provider, so it is not usable until you connect one.** It has no passwords and no sign-up of its own: the first person to sign in through the provider creates the workspace and becomes its administrator, so connect it before anyone else reaches the address.

**To connect an OIDC provider** (Authentik, Keycloak, Authelia and so on):
1. In the provider, make an OAuth/OIDC application for Outline with the redirect address `<the app's address>/auth/oidc.callback`, and note its client id and secret.
2. In the app's variables, set `OIDC_CLIENT_ID` and, if your provider is not an Authentik on this tailnet (what the defaults assume), `OIDC_AUTH_URI`, `OIDC_TOKEN_URI` and `OIDC_USERINFO_URI`, and save. The four cannot be left empty: the app refuses to start with a client secret and no client id.
3. Put the client secret in: the install stored a placeholder (`later`), so run `qh outline --secret outline-oidc-client-secret --apply` and paste the real one. The app restarts.

**E-mail** (invitations and notifications) is optional and separate from the sign-in: uncomment and fill in the `SMTP_*` lines in the app's variables.

**Uploads** are kept in the data folder and the documents in PostgreSQL; Redis holds the live-editing state and the queues. The panel's backup stops the app and copies the data.

**The licence is the Business Source License 1.1**: free for your own use, but you may not offer Outline to others as a commercial document service.
