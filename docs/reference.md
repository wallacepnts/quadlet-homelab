# Reference

## On the host

```
~/.config/containers/
├── systemd/
│   ├── <app>.container         # one quadlet file: loose
│   └── <app>/                  # two or more: a subfolder of its own
│       ├── <app>-net.network
│       └── <app>.container
├── secrets/<app>/*.txt         # the secrets' source files — never versioned
├── env/<app>.env
└── volumes/<app>/{config,data}
```

Loose or subfolder is decided by how many Quadlet files the service has, not by
how many containers.

## In the repository

```
apps/<app>/
├── <app>.container
├── <app>-net.network       # only for a stack that talks to itself
├── .env.example            # the .env of the main unit (<app>.env.example when the app has more than one env file)
├── <unit>.env.example      # a unit with an env file of its own (EnvironmentFile=…/<unit>.env), declared in app.json "config" if the unit is optional
├── app.json                # everything the app says about itself: see manifest.md
├── icon.svg                # the logo (or .png, .webp, .jpg)
├── icon-dark.svg           # only if the logo differs in the dark theme (same formats)
├── options/                # only for an app with install options (app.json "options"): what each value carries
│   ├── <key>-<value>.env.example        # KEY=value lines the value turns on in the main unit's .env
│   └── <key>-<value>.container.conf     # Quadlet lines the value adds to the main unit's drop-in ([Container] / [Service])
└── screenshots/            # optional: 1.png, 2.png ...
```

**Variables and unit lines never go in `app.json` or in a `.container`.** A variable is in an `.env.example` (the default) or in an
`options/<key>-<value>.env.example` (what an install mode turns on); a line a mode adds to the main unit is in an
`options/<key>-<value>.container.conf`. The manifest only names the options, their values, the units and the secrets they need. `check.py`
reads `options/` against the manifest (a file named after no option value, a line of the wrong shape, a `.container.conf` the Quadlet
generator refuses). The suffix is `.env.example`, not `.env`: `.gitignore` ignores `*.env`. The sheet shows what a mode adds to the unit in
Customize → Advanced.

There is no README per app: `app.json` holds the title, the one-line description in both languages, the
category, the notes the panel shows, the secret recipes and the rest ([the manifest](./manifest.md)), and the
row in the root README's services table is generated from it.

At the root, `qhui.py` holds the language detection and the colouring the
three tools share.

## Anatomy of a `.container`

```ini
[Unit]
Description=<app>

[Container]
Image=<registry>/<image>
ContainerName=<app>

Network=tsdproxy-net.network
PublishPort=<host>:<container>

EnvironmentFile=%h/.config/containers/env/<app>.env
Secret=<app>-<name>,type=env,target=<VAR>

Volume=%h/.config/containers/volumes/<app>/data:/data:Z

ReadOnly=true
Tmpfs=/tmp:size=64M
DropCapability=ALL
PidsLimit=256
NoNewPrivileges=true

HealthCmd=CMD-SHELL curl -fsS -o /dev/null http://127.0.0.1:<port>/ || exit 1
HealthInterval=30s
HealthTimeout=5s
HealthRetries=3
HealthStartPeriod=20s
HealthOnFailure=kill
Notify=healthy

Label=tsdproxy.enable=true
Label=tsdproxy.name=<app>
Label=tsdproxy.port.web=443/https:<port>/http

[Service]
Restart=always
TimeoutStartSec=60

[Install]
WantedBy=default.target
```

Inside `[Container]` every unit keeps the same blocks, in the same order, a
blank line apart: **identity** (`Image`, `ContainerName`, `Exec`), **network**
(`Network`, `PublishPort`), **configuration** (`Environment`, `EnvironmentFile`,
`Secret`), **data** (`SecurityLabel*`, `Volume`), **host** (`AddDevice`,
`ShmSize`, `PodmanArgs`), **hardening** (`ReadOnly`, `Tmpfs`, capabilities,
`User`, `PidsLimit`, `NoNewPrivileges`), **health** (`Health*`, `Notify`), and
the **labels**, one block per prefix. The list lives in `LAYOUT` in `qhui.py`.

It is enforced, not suggested: `check.py` fails a unit that is out of it, and

```bash
python3 check.py --format
```

rewrites every unit (and `_template/`) into it. Nothing but order and blank
lines changes — a comment moves with the line under it, a commented-out block
(a "switch" like the one in `gluetun`) moves whole and after the
active lines it talks about, and repeated keys keep their order. It was
checked against what Quadlet generates for every unit: the podman arguments
come out the same.

A unit carries no dashboard or update-watcher labels (`homepage.*`, `wud.*`): the store's
catalog reads what it shows from elsewhere. The name, icon and description come from the
README tables; the category is `category` in the service's `app.json`, one of the categories of
`qhui.TAXONOMIA` (the awesome-selfhosted ones, eight groups; see [the manifest](./manifest.md#categories)).
A value outside the table, or none, fails `check.py`, which is what keeps the catalog from growing a category of one. The tailnet address is derived from
`tsdproxy.name`.

`%h` is the user's home, expanded by systemd. `${TAILNET}` comes from
`~/.config/environment.d/tailnet.conf` and stays literal in `systemctl cat` —
`podman inspect` shows the resolved value.

A `Network=` or a `Volume=` pointing at another Quadlet already injects
`Requires=`/`After=`; do not declare them again.
