**First access: create your account right away.** Sign-up is open to whoever reaches the address, and the first account (id 1) is the administrator. Once yours exists, set `NEXT_PUBLIC_DISABLE_REGISTRATION` to `true` in the app's variables (then invite people from the admin page).

**Saving**: paste a link, or use the browser extension or the phone app (point them at the tailnet address and make a token under *Settings → Access Tokens*). Each link takes a few seconds: the worker opens it in a headless Chromium and keeps a screenshot, a PDF, a single-file HTML and a readable copy in the data folder (`archives/`). Pages behind a login are saved as the login page. The archive grows with the library.

**Search** is done by Meilisearch, on the app's own network, with its index in its own folder; the links themselves are in PostgreSQL.

**To invite people to a collection** they need an account here: Linkwarden has no anonymous editing, only public read-only collections.
