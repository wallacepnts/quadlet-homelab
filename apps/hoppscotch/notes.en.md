You can use it right away without an account: requests and collections then stay in your browser.

**Signing in** (to sync and share) needs one of: an SMTP server, to receive the sign-in link by e-mail, or an OAuth app of GitHub, Google or Microsoft. Set it up on the first access to `/admin`; the first account to sign in there becomes the administrator.

Requests are sent by your browser, so an API that refuses other origins (CORS) fails: use the browser extension, or the proxy option in the app. The default proxy is Hoppscotch's public one, outside your server.
