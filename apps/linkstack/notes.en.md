The first access opens a setup wizard: create the administrator there right away, before anyone else reaches the page. The image ships with `APP_DEBUG=true`, which shows error details to visitors: turn it off in the admin panel (Config) before making the page public.

The application and your data live together in `~/.config/containers/volumes/linkstack/htdocs/`, copied from the image at the first start. So **new versions are installed by LinkStack itself** (the update notice in the admin panel); updating the app in this store changes PHP and Apache, not LinkStack.

The visitors need to reach your server: in a tailnet only, the page is visible just to your devices.
