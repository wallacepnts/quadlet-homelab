The first account you register becomes the administrator; the sign-up mode (open, invite only, closed) is under Settings: close it once you are in. There is no default login.

It runs a web process and a Sidekiq worker on the same image; the worker does the background jobs (balances, net worth, syncs). If the page says "no Sidekiq worker is connected", `sure-worker` is still starting (it comes up after the web unit) or stopped.

**The tailnet address (HTTPS) works as shipped; the plain-HTTP LAN address does not**: `RAILS_ASSUME_SSL=true` in `sure.env` makes Rails reject the sign-up and the login over HTTP (`The change you wanted was rejected`). For an install reached only on the LAN (`--access local`), set it to `false` and restart `sure`; the tailnet address then stops working.

The project's optional `backup` sidecars are not included: the panel's backup covers the data folders. The AI assistant needs `OPENAI_ACCESS_TOKEN` (or a compatible server) in `sure.env`.
