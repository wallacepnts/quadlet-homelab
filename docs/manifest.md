# The app manifest: `apps/<app>/app.json`

Everything an app says about itself lives in one file, next to its units. It is the model of
[CasaOS's app store](https://github.com/IceWhaleTech/CasaOS-AppStore) — there an app is a compose file
with an `x-casaos` block holding its metadata — in JSON of our own, beside the Quadlet units instead of
inside them.

A folder is therefore the units, the `.env.example` if there is one, this file, and the logo. There is no README
per app and no `install.ini`: the services table in the root READMEs is generated from the manifests, and the panel shows
the notes. The descriptions and the notes are written in English and Portuguese.

```json
{
  "title": "Memos",
  "short_desc": { "en": "Quick notes.", "pt": "Notas rápidas." },
  "description": { "en": "…", "pt": "…" },
  "author": "usememos",
  "source": "https://github.com/usememos/memos",
  "docs": "https://www.usememos.com/docs",
  "category": "Productivity",
  "units": { "memos": { "upstream": "usememos/memos" } }
}
```

Each file starts with `"$schema": "../app-schema.json"`, which makes the editor (Zed, VS Code) complete the keys
and underline a wrong one while you type. `apps/app-schema.json` is built from `manifest.py`
(`python3 check.py --schema` rewrites it, and `check.py` fails when it is stale).

The text is canonical, the way Runtipi writes its `config.json`: one key per line, keys in the order of the table
below, a short object or list kept on its line (`"units": { "memos": { "upstream": "usememos/memos" } }`) and one
that would pass 110 columns (an `{en, pt}` pair with a long text, say) broken into one entry per line. Do not format it by hand: write it any way and run `python3 check.py --format`, which
`check.py` also demands.

and, beside it, the logo and the screenshots as plain files:

```
apps/memos/
├── memos.container
├── app.json
├── notes.en.md              # only for an app that needs one: what to do first, and notes.pt.md beside it
├── icon.svg                 # the logo: icon.svg, .png, .webp or .jpg, up to 512 KB
├── icon-dark.svg            # optional: the logo shown in the dark theme (same formats); icon.svg stays the one for the light theme
└── screenshots/             # optional: 1.png, 2.png ... up to six, up to 1 MB each
```

## The notes

`notes.en.md` and `notes.pt.md` hold what the person has to do at the first run, or what could hurt them: turn signup
off, change a default password, a library that has to be put in place. **Only an app that needs one has them**, always
both languages, up to 2,500 characters each (`check.py` enforces both). Anything longer, or about how the unit is built,
belongs in `docs/` (the measured hardening is in `docs/hardening.md`). The panel shows them in the app's screen.

## The fields

| Field | Required | Meaning |
| --- | --- | --- |
| `title` | yes | The name shown in the store and in the services table. |
| `short_desc` | yes | `{en, pt}`: one short, plain sentence each, up to 70 characters, no dash or parenthesis (*A media server for your home collection.*). It is the description in the table and on the card. Caveats go in `notes`. |
| `description` | yes | `{en, pt}`: what the app is, in a few lines. The panel shows it when the app is opened. |
| `author` | no | Who makes the project (the owner of `source`). |
| `source` | no | The project's repository, an https URL. The panel links it, and the issues and releases come from it. |
| `website` | no | The project's home page, an https URL. |
| `docs` | no | The project's documentation, an https URL. |
| `demo` | no | A live demo of the project, an https URL. Shown with the other links at the end of the app's store page. |
| `video` | no | A video that shows the project (a talk, a tour), an https URL. Shown with the links. |
| `license` | no | The project's licence, as an SPDX identifier (`MIT`, `AGPL-3.0`, `Apache-2.0`…) or its name when it has none. Shown in the card of the app's store page. |
| `architectures` | no | `["amd64", "arm64"]`: what the image runs on, when known (the panel asks the registry too). |
| `category` | no | **Required.** One of the categories in `qhui.TAXONOMIA` (the store's categories; the group above it comes from the table, never written here); `check.py` refuses any other name. Infrastructure with no place among them (homepage, postfix, toolbx) has none. |
| `tags` | no | `["network", "privacy"]`: what the app is about, across the categories: at most 5, each one of `TAGS` in `qhui.py` (the store shows them in the app's facts, a click searches for the tag, and the search finds them). The English label is the key in words; the Portuguese one is the table's. |
| `min_podman` | no | `"6.1"`: a floor above the 5.4.2 every app already needs, for a unit that uses a Quadlet key newer than that. Never below 6.0 (`check.py` refuses it). |
| `requires_https` | no | `true`: the app breaks over plain HTTP (a vault, a service worker). The panel warns when it is reached by the local network only. |
| `no_gui` | no | `true`: the app has no web interface (a runner, a mail relay, a toolbox); the store shows no address and no Open button, whatever port it publishes. |
| `deprecated` | no | Text: why it is discontinued. The store offers no install. |
| `secrets` | per `Secret=` | `{"<secret>": "rand-hex 32"}`: how each secret is made (`rand-hex N`, `rand-base64 N`, `rand-urlsafe N`, `rand-alnum N`, `shell <cmd>`, `manual <text>`). |
| `validate` | no | `{"<secret>": "shell <cmd>"}`: a check of a `manual` secret that only the far end can judge. The value arrives on stdin. |
| `expires` | no | `{"<secret>": {"days": 90, "refused": "<regex>"}}`: a `manual` secret that stops working on its own. `days` is its lifetime, counted from when it was stored (the store warns 14 days ahead); `refused` is what, in the main unit's log since the last start, means the far end refused it. One or both. The store then offers a field to replace it (`qh <app> --secret <name>`). |
| `config` | no | `{"<file in the folder>": "<where it lands on the host>"}`: auxiliary files `qh` copies once and never overwrites. |
| `managed` | no | `{"<file in the folder>": "<where it lands on the host>"}`: the app's own files — a `Containerfile`, a start script — that `qh` copies at every install and update, overwriting what is there (unlike `config`, which becomes the person's after the first copy). `check.py` checks that the files exist. |
| `vars` | per `${VAR}` in a `Volume=` | `{"MEDIA_DATA_DIR": "~/data"}`: the systemd variables a unit uses, and the default the install offers. |
| `ask` | no | `{"<manual secret or vars name>": {"type": "password", "label": {"en": "…", "pt": "…"}, "hint": "…", "min": 12, "max": 64, "regex": "…", "pattern_error": "…", "required": true}}`: how the install form asks it, the way Runtipi's `form_fields` does. `type` is `text` (default), `password`, `email`, `number`, `url` or `path`; `label`, `hint`, `placeholder` and `pattern_error` are a text or an `{en, pt}` pair; `min`/`max` are a length (a range for `number`); `regex` must match the whole value. `default` (a `manual` secret only) makes it optional: left empty, the secret is created with that value, or with what the `.env` had for the variable the `Secret=` sets, whose line then leaves the `.env`; the app's page has a field to change it. The browser checks it as you type and the server checks again before anything is installed. |
| `login` | no | `{"user": "admin", "password": "<secret>"}`, or `{"credentials": "<secret>"}` when one secret holds `user:password`: what the install prints. |
| `downloads` | no | `[{"file": "data/client-config.yml", "label": {"en": "…", "pt": "…"}, "hint": {…}}]`: a file the app generates for its clients (the any-sync client config), offered as a download on the app's page once installed. `file` is a path inside the app's volumes folder, with no leading `/` and no `..`. |
| `choices` | no | `{"VERSION": {"question": "…", "options": [{"value": "11", "label": "Windows 11"}, "10"]}}`: a pick from a fixed list that only matters on the first install. An option is `{value, label}` or just the value. The first is the default. | **What an answer also sets** lives in the app's folder, not in the manifest: `choices/<KEY>-<value>.env.example` (`KEY=value` lines written in the same `.env` when that answer is chosen; the language of a Windows also sets `REGION` and `KEYBOARD`). `check.py` checks the names against the questions.
| `options` | no | `{"database": {"question": "…", "default": "postgres", "values": {"postgres": {"label": "PostgreSQL", "units": ["app-postgres"], "secrets": ["app-db-password"]}, "sqlite": {"label": "SQLite"}}}}`: a choice the developer offers at the first install (`question` and each `label` are a text or `{"en": "…", "pt": "…"}`). A value names the optional `units` it switches on and the `secrets` it needs (each with a recipe in `secrets`); with `image_suffix` (`"-minimal"`) it runs the main unit's image under the same tag with that suffix (a lighter variant of the same release; needs a tagged `Image=`), With `image` (`{"repo": "lscr.io/linuxserver/app", "tag": "{version}"}`, the tag shape is optional) it runs the main unit as another build of the same app, such as the linuxserver.io one: the unit's `Image=` is the default build, the version pin follows the chosen repository, and what that build needs (another user, capabilities, a writable root, its variables) is the drop-in and the `.env.example` of the value; a build is chosen at the first install and kept, since its configuration is not the other's. **Nothing else a value changes is in the manifest**: the lines it adds to the main unit are a drop-in file in the app's folder, `options/<key>-<value>.container.conf` (Quadlet lines under `[Container]` / `[Service]`; the store shows them in Customize → Advanced), or `options/<key>-<value>.<unit>.container.conf` for the lines it adds to another unit of the stack (written only when that unit is installed), and the variables it turns on are in `options/<key>-<value>.env.example` (`KEY=value` lines); `qh` `qh` writes them into the main unit's `.env` when the line is missing, commented out or still the value of the `.env.example`; one you changed is kept. A unit no value names is always on. A unit that a value named, and that the chosen values no longer name, is stopped and its files removed at the next update (its data stays). With `group` (a text or `{"en","pt"}`), a two-value option is shown as a checkbox under that group's title, apart from the install mode (checked = the value that is not the `default`). With `requires` (`"nvidia-gpu"`) a value says it needs something of the host: `qh` looks (for the NVIDIA GPU, a CDI spec in `/etc/cdi` or `/var/run/cdi`, which `nvidia-ctk cdi generate` writes) and warns before installing, and the store warns on the install screen while the host lacks it; it warns, it does not block, since the toolkit may be set up right after. At least two values; `default` is one of them. |
| `variants` | no | `{"choice": "VERSION", "values": {"xp": {"name": "xp", "title": "Windows XP", "icon": "icons/xp.svg", "bg": "#e9f1fb", "bg2": "#c9dcf2"}}}`: each value of one of the install `choices` is a system of its own. The install becomes an instance named for it (`windows-xp`: container, units, data folder, `.env`, secrets and tsdproxy name), with the title, the logo (a file in the app folder, `icons/`) and the plate colour of that system, and with the question already answered (its `.env` carries `VERSION=xp`). `name` is lower case letters, digits and hyphens, one per value; a system installed twice is refused, and another one goes beside it. `check.py` checks the names, the colours and that each logo exists. |
| `widgets` | no | `[{"type": "immich"}, {"type": "sonarr", "unit": "vm-qemu"}]`: a few numbers from inside the app, shown on its tile and in its panel (photos in Immich, blocked queries in AdGuard…). `type` is one the store can read (`svcwidgets.TYPES`: immich, adguard, paperless, uptime-kuma, sonarr, radarr, jellyfin); `unit` only in a folder of several. The key each one needs is typed in the panel and kept on the server, never in the manifest. |
| `scripts` | no | `[{"name": {"en": "Reload the gallery", "pt": "Recarregar a galeria"}, "command": "python manage.py seed_gallery", "unit": "app-api"}]`: up to 12 commands of the app, shown as buttons above the terminal of the container named by `unit` (the main one by default); a click types the line into the terminal and runs it. One line each, up to 500 characters; `unit` has to be a `.container` of the folder. |
| `icon` | no | `{"bg": "#12352a", "fit": 1.2, "tone": "dark"}`: how the logo sits on its plate in the panel, each key optional. `bg` is the plate's colour (for a logo that does not show on the automatic one), and `bg2` ends a gradient that starts at `bg`; `fit` (0.8 to 1.4) scales the logo, which the panel measures itself otherwise; `tone` is `light`, `color`, `dark` or `full` (the logo fills the plate; a `bg` given with it shows behind the see-through parts of the picture, for a mascot cut out of its background). An app with an `icon-dark.*` beside its `icon.*` has two logos: the panel uses the one that reads on the plate's colour (the `icon-dark` one on a dark plate), or follows the theme when no colour is set, and the person can fix the version in the customization. |
| `backup` | no | `{"mode": "stop", "exclude": ["upload/thumbs"]}`: stop the service for the copy, and the folders that rebuild themselves. |
| `units` | no | Per unit, below. |

## `units`

One entry per `.container` that needs one, keyed by the unit's basename:

| Field | Meaning |
| --- | --- |
| `upstream` | Where its version comes from: `owner/repo` (a GitHub release), `registry:<regex>`, `compose:<owner>/<repo>:<file>` (a sidecar pinned to what the app's compose validates), or `-` (nothing comparable). Left out, it is derived from the image name where the convention holds (`ghcr.io/<org>/<repo>`, `docker.io/<org>/<repo>`). |
| `image` | The shape of its tag when it is not just the version: `v{version}`, `{version}-alpine`, `{version:2}`. A unit whose `Image=` has **no tag** is a release-following image, `qh` pins the latest release on the host (see [auto-update](./auto-update.md)), and the shape is `{version}` unless this says otherwise. |
| `title` | The name the store gives this container, a text or `{"en": "…", "pt": "…"}`. |
| `db` | A unit that is a database: `{"kind": "postgres", "user": "app", "database": "app", "password": "<secret>"}` (`kind` is postgres, mariadb, mysql, redis, valkey or mongo; the password names one of the app's `secrets`; `host` and `port` are optional, the host is the unit's network alias and the port the kind's own). The store shows the unit's **Credentials** page (user, password with an eye, database, internal host and port, the connection URL, each with a copy button), a tag with the kind, a shortcut to publish its port on `127.0.0.1`, and for PostgreSQL and MariaDB a **dump** taken while it runs, with download and restore (the restore asks for the database name and needs the app's other containers stopped). |
| `login`, `choices` | As above, for a folder of independent services that do not share one. |

## Categories

Six categories split further into **kinds**, as on the site (Media Streaming: Music & Audio Streaming, Media Servers, Video Streaming; File Transfer, Document Management, Communication, Games, Software Development likewise; `SUBCATEGORIAS` in `qhui.py`). An app's `category` may name a kind, and then it is in the category too: where the category has kinds, put the app in the one that fits. Every group, category and kind has an icon (`ICONES`, the names of [Phosphor](https://phosphoricons.com) icons, MIT, the set the site draws with).

The store's categories follow the [awesome-selfhosted](https://awesomeselfhosted.dev) list: **eight groups, each with its categories** (Media; Files & documents; Notes & knowledge; Communication; Work & business; Home & life; Web & publishing; Dev & infrastructure), in the same names and order. An app has **one** category, `category` in its `app.json`; the group comes from the category, so it is never written twice. A category with no app here is hidden by the store, not removed from the table.

The rule for choosing: the category is **what the app is for**, not what it is made with or how it is run. When two fit, the one the project's own description names first; *Miscellaneous* is the last resort, not a place to park what has not been read.

The twelve categories of the old flat list (kept here for whoever comes from it) have no place of their own and were spread by what each app does:

| Flat category | Where its apps go |
| --- | --- |
| AI | Generative AI (an app that uses a model for something else goes where that something is) |
| Downloads | Media Management (torrent, Usenet and media downloaders); File Transfer (downloaders of plain files) |
| Monitoring | Self-Hosting Platforms (metrics, uptime and logs of the host and its containers) |
| Virtual Machines | Self-Hosting Platforms |
| Network & Security | Proxy, DNS, Remote Access (VPNs, overlay networks), Network Utilities (the rest); a password manager goes to Password Managers |
| Home | Home Automation & IoT, Inventory Management, Recipe Management, Health and Fitness, by function |
| Personal | Money & Budgeting, Health and Fitness, Genealogy, Travel Organization, by function |
| Tools | by function; what is left goes to Miscellaneous |
| Productivity, Media, Files, Automation | by function (Productivity is the largest and is split first) |

The infrastructure has a category like any other app (homepage is a Personal Dashboard, postfix a Mail Transfer Agent, toolbx and gitea-runner IDEs & Dev Tools): there is no app without one.

## Generated, not written

The services table in `README.md` and `docs/pt-BR/README.md`, between the `services:begin` and
`services:end` markers, comes from `title`, the logo file, `short_desc` and `category`: a line of links to the groups, then a heading per group and a
heading and a table per category, in the order of `qhui.TAXONOMIA`, the apps with no category last, under *Infrastructure*. A group or
category with no app is left out. `python3 check.py --readme` rewrites it, and `check.py` fails when it is out of date.

## What the CasaOS format has that this does not

CasaOS carries `developer`, `tips.before_install`, `port_map`, `index`, `scheme`,
`thumbnail`, `release_notes`, and a description for every
port, volume and environment variable. Here the architectures come from the registry, the port and the address from
the units, the release notes from GitHub, and the notes cover `tips`. The licence was left out on
purpose, and so were comments: why a recipe is shaped the way it is belongs in `docs/`, not in the manifest.

## Checking

`python3 check.py` validates every manifest: the required fields, the logo file, the category, the
shape of each object, an unknown top-level key (a typo), and the rules of each part (a recipe for every `Secret=`, a
`login` that names a real secret, a `vars` default for every `${VAR}` in a `Volume=`, the shape for every unit
without a tag). `python3 manifest.py --selftest` tests the reader.
