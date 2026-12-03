**Sign-in is one password, no user name.** The install generates it; the panel's login button shows it again. Under the hood the server stores only a hash of it (Argon2id, made at the install from that password), so changing the password later means reinstalling the app's secrets, not editing a field.

**Everything stays on your server**: accounts, holdings and transactions are in one SQLite file in the data folder. Market prices and exchange rates are fetched from public sources by the server itself; nothing about your portfolio leaves it.

**To start**: create an account, then import your history from a CSV (*Activities → Import*) or add transactions by hand. The address must be the tailnet one: the server only accepts sign-ins coming from its own origin (`WF_CORS_ALLOW_ORIGINS`), so the plain local address is refused.
