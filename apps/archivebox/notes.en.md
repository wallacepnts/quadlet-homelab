**Sign in at the tailnet address.** The login is `admin` with the password the install shows (the panel's login button shows it again). The address must be the tailnet one: ArchiveBox marks its login cookie *Secure* because its `BASE_URL` is https, so a browser on the plain local address (`http://<ip>:8164`) cannot sign in (403). With the access set to local only, change `BASE_URL` and `CSRF_TRUSTED_ORIGINS` in the app's variables to that `http://` address.

**Adding pages**: *Add* in the interface takes URLs, a bookmarks export or an RSS feed; the browser extension (ArchiveBox Exporter) sends pages straight from the browser, with an API key made in the admin. Each page takes about a minute: it runs a headless Chromium and some twenty extractors.

**Nothing is public by default**: the index needs a login (`PUBLIC_INDEX=False`) and nothing is sent to archive.org (`ARCHIVEDOTORG_ENABLED=False`). JavaScript inside archived pages does not run when you replay them (`SERVER_SECURITY_MODE=safe-onedomain-nojsreplay`), which keeps an archived page from acting in your session.

**It grows**: every page keeps several full copies. Watch the size of the data folder.
