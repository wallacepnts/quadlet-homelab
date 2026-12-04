**First access: create your account right away.** Sign-up is open and the e-mail is not verified, so until the people you want have accounts, anyone who reaches the address can create one. When they do, add `disable-registration` to `PENPOT_FLAGS` in the app's variables (the front end and the back end both read it) and restart.

**It is a whole stack, as the project's compose ships it**: the front end (the app itself), the back end, the exporter that renders PNG, SVG and PDF in a headless browser, the admin console (`/admin` on the same address, with the project's own login), the MCP server for AI assistants, PostgreSQL, Valkey and Mailpit. The back end and the exporter are heavy (about 1.7 GB and 1 GB of memory in use).

**The address matters**: `PENPOT_PUBLIC_URI` in the app's variables must be the one you type in the browser (the tailnet one by default). The admin console keeps its own copy of it, so change both.

**Mailpit is the project's catcher for outgoing e-mail**: nothing leaves the machine. Password recovery and invitations arrive in its page (`penpot-mail` on the tailnet). To send for real, put your SMTP server in the `PENPOT_SMTP_*` variables of the back end.

**Usage statistics are off** (the project's compose turns them on); set `PENPOT_TELEMETRY_ENABLED=true` in the back end's variables to send them.

**Your files** are in the database and in the assets folder (uploaded images and exports). The panel's backup stops the app and copies both.
