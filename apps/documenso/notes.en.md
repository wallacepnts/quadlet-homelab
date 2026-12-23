**Set up e-mail before anything:** edit the `NEXT_PRIVATE_SMTP_*` lines of the `.env` and restart. Accounts are confirmed by e-mail, and signing requests go by e-mail. After creating your accounts, set `NEXT_PUBLIC_DISABLE_SIGNUP=true`.

Documents are sealed with a **self-signed certificate** generated at install: PDF readers show the signature as from an unknown issuer. People outside your tailnet cannot open the signing link unless the server is published to them.
