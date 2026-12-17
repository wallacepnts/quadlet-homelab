**First access: create your account right away.** The first account that signs up is the administrator, and sign-up is open (the e-mail is not verified). When the accounts you want exist, set `ALLOW_REGISTRATION=false` in the app's variables and restart.

**The AI providers need keys.** The variables ship as `user_provided`, so the chat asks each person for their own key; to use one OpenAI or Anthropic key for everyone, type it in the key fields on the app's page (it is kept as a podman secret); Google's stays in `GOOGLE_KEY`, in the app's variables. Other providers and custom endpoints (Ollama, any OpenAI-compatible server) are added as the project's documentation shows, in `.env` variables or in a `librechat.yaml` (the app logs that it did not find one; it is optional).

**It is the whole stack of the project's compose**: the app, MongoDB, Meilisearch (the search of your conversations), a PostgreSQL with pgvector and the RAG API, which reads the files you attach, and the admin panel (`librechat-admin` on the tailnet, signing in with an administrator of the app). The RAG API here is the "lite" image: it does not embed on this machine, it asks a provider, so type your OpenAI key for attached files on the app's page (or choose another provider as its documentation says).

**The address matters**: `DOMAIN_CLIENT` and `DOMAIN_SERVER` in the app's variables must be the one you type in the browser (the tailnet one by default). The admin panel keeps its own copy (`VITE_API_BASE_URL`), so change both.

**It refuses `curl` and similar tools** as a client (a browser-like User-Agent is needed), which only matters if you script against its API.

**Your data**: conversations in MongoDB, vectors in PostgreSQL, uploads and generated images in the app's folders. The panel's backup stops the app and copies all of them.
