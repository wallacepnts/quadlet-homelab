**Nothing is stored on the server.** The editor runs in the browser, so documents stay on the device (open and save `.docx`/`.odt` from the browser); the server only hands out the page, which also works offline once installed as an app.

**Shared editing** is the install option: with the relay, the app offers *Collaborate…*. Set `ALLOWED_ORIGINS` in the relay's variables to the address people really open (the tailnet one by default; with `--access local` it is `http://<host-ip>:8116`), or the relay refuses the connection with a 403.

**AI assistant, dictation and templates from the server** (the `EDENTEXT_*` variables of the project's `docs/self-hosting.md`) make the image write its config at start, which the read-only root of this unit does not allow: to use them, set `ReadOnly=false` in a drop-in of the unit.
