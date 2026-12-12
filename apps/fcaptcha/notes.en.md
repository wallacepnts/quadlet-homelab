The widget script and the API are served from this address; point your pages at `https://fcaptcha.<your-tailnet>.ts.net` (`data-endpoint`) and your backend at `/turnstile/v0/siteverify` or `/recaptcha/api/siteverify` instead of the provider's. Both secrets were generated at install: changing `fcaptcha-secret` invalidates the tokens already issued.

Visitors outside the tailnet cannot reach a tailnet address: for a public site, put the server behind your own public proxy and set `FCAPTCHA_ALLOWED_HOSTNAMES`.
