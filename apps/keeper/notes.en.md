CalDAV, iCloud, Fastmail and ICS calendars work as they are. Google and Outlook need your own OAuth client: create it in their developer console and add `GOOGLE_CLIENT_ID`/`GOOGLE_CLIENT_SECRET` or `MICROSOFT_CLIENT_ID`/`MICROSOFT_CLIENT_SECRET` in the app's settings.

Sign in through the tailnet address: other addresses are refused unless listed in `TRUSTED_ORIGINS`.
