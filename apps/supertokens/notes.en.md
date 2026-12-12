This is only the core: an API with no screen. Your backend (with a SuperTokens SDK) calls it at `http://127.0.0.1:8237` from this computer, or at `http://supertokens:3567` from a container on the `supertokens-net` network, sending the API key as the `api-key` header (the `supertokens-api-key` secret). It is published on this computer only; the core has no key by default and the project says to keep it private.

Core 12 uses `postgresql://` addresses; `postgres://` stops it at start. The dashboard (user management) is a separate piece and is not installed here.
