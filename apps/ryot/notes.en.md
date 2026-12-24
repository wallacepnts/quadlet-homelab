**First access**: open the address and register your account: the first one is the administrator. Then close sign-up with `USERS_ALLOW_REGISTRATION=false` in the settings file. The password shown on this page is not your login: it is the **admin access token**, asked by administrative actions.

Movies and shows need a TMDB access token, and video games a Twitch client ID and secret; both go in the settings file. Books work without a key.

The project collects anonymous usage statistics by default; `DISABLE_TELEMETRY=true` turns it off. The Pro features need a paid key from the project.
