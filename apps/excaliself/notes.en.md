The first person to open the page becomes the admin; after that, accounts are by invitation only. The address in `BASE_URL` is the tailnet one (`https://excaliself.<your-tailnet>.ts.net`): sign in there, not through the port, or the session cookie is refused.

Run one copy only (the project says so). The Claude and ChatGPT connectors of its MCP endpoint need the page reachable from the internet over HTTPS; Claude Code also works inside the tailnet.
