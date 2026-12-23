# Tools

All three speak Portuguese when the system does, like `qh`. `QH_LANG=en` or
`QH_LANG=pt` forces either, and `NO_COLOR=1` turns the colouring off — which
is also off automatically whenever the output is not a terminal.

## `qh-check`

Reads every unit in `apps/` and fails on what breaks silently. It also runs in
CI on every push, so an error here fails the build.

```bash
qh-check
```

What it catches: a unit whose basename does not match the app, two services
publishing the same host port, a `Secret=` with no recipe in `app.json`, a
service missing from the README's services table, a service README whose
pinned-version line no longer matches its units, a `PodmanArgs=` carrying what
Quadlet has a key for or a space it will not survive, a row in
[`hardening.md`](./hardening.md) that no longer matches its unit, `$` in
`HealthCmd` without the double escape, a backslash in a `Label=` value, an unquoted value with
spaces, `Notify=healthy` without a `HealthCmd`, and a unit out of the standard
layout — the blocks described in [the reference](./reference.md#anatomy-of-a-container).
That one it also fixes:

```bash
qh-check --format      # rewrites every unit into the layout; order and blank lines only
```

It also runs every unit through **Podman's own Quadlet generator** (`quadlet -dryrun -user`,
all the units in one directory as on the host), which knows what the rest of the file does not: an
unsupported key, a `Network=` naming a file that is not there, a section it cannot read. Those
used to show up at install. It runs when the machine has a generator at Podman 5.4 or newer and is
skipped quietly otherwise; `qh-check --quadlet` makes its absence an error, which is what CI uses
(a separate job, in the official `podman/stable` image, since the runner's Podman is older than
the keys need). The generator does not interpret every value (`Notify=maybe` passes), so this is a
floor under the other checks, not a substitute for them. The store's Customize screen already
validates a drop-in with the same generator before it writes it.

**Selkies desktops** (the apps whose env file sets `CUSTOM_USER`, such as obsidian, libreoffice, calibre): `check.py` requires `ShmSize=`, the `PASSWORD` secret, and that the published port, the `HealthCmd` port and the `tsdproxy.port.web` label name the same port (the image's `CUSTOM_PORT` decides it: calibre listens on 8080, the others on 3000); `# check: ignore selkies <reason>` waives it.

**The Podman floor** (rule 23): `check.py` also reads each unit's Quadlet keys against `QUADLET_KEY_SINCE`
(`qhui.py`, the release that introduced each key newer than the minimum) and fails an app whose newest key is above 5.4.2 without a
`min_podman` in `app.json` at least that high, and an app that declares one below 5.4.2. `qh` takes the same table as the service's floor and refuses an
older host. To judge a new Podman release before the host has it, run its generator over all the units:

```bash
mkdir /tmp/u && cp apps/*/*.container apps/*/*.network /tmp/u/
podman run --rm -v /tmp/u:/units:ro,Z -e QUADLET_UNIT_DIRS=/units \
  quay.io/podman/stable:v6.2.0 /usr/libexec/podman/quadlet -dryrun -user
```

(an error line names the unit; no line other than "Loading source unit file" is a clean run).

A port published on `127.0.0.1` is an exception to the LAN-by-default rule, so `check.py` asks for
`# check: ignore loopback <reason>`.

To waive a rule deliberately, the unit says so and the reason is required:

```ini
# check: ignore ports vm-windows and vm-windows-arm never run together
```

## `qh-updates`

Compares every `Image=` tag against the project's latest GitHub release and
prints only what is outdated. `--all` adds what is up to date and what could
not be compared.

```bash
qh-updates
```

The GitHub repository is derived from the image name where that works, and
`app.json` carries an `upstream` override where it does not — the image is
often not named like the repository (`dockurr/windows` against `dockur/windows`).

`--bump` takes what it found: it rewrites `Image=` and every place that mirrors
it — the per-unit page and Version column of a folder that documents its units apart.
The root README's services table carries no version. Without `--apply` it only
shows the plan.

`--host` compares what is installed on this machine instead of what the
repository pins, so you can tell what is behind upstream even before the
repository is bumped. `--json` prints every row as JSON, which is what the
store reads.

```bash
qh-updates --host            # installed here, against each project's release
qh-updates memos --bump      # one service only (folder or unit names)
```

```bash
qh-updates --bump            # what it would take
qh-updates --bump --apply    # take it
```

It refuses a major, listing them for you to take one at a time with `--major`.
Rule 9 of the [conventions](./conventions.md) is that a version is chosen, not
received: wud 9 exits at startup without an administrator that did not exist
before, wger 2.7 converts old data with a setting that has to be right first and
cannot be changed after. The refusal is a filter and not a guarantee — a
calendar version has no major, so 2026.8 to 2026.9 reads as a minor and carried
eight breaking changes. Reading the release notes is still the job.

A sidecar tracked by `compose:` is bumped to what that compose declares,
digest included. When the compose runs two images of the same name — Postiz's has
`postgres:17-alpine` for the app and `postgres:16` for Temporal — the one whose tag
is shaped like the pinned one is the one compared. Taking the first made the
Temporal database read as a major behind.

Before asking whether a newer image exists, it asks whether the pinned one still
does, and reports what does not as gone. Two got there by different roads: the
Chrome image karakeep used was withdrawn from its registry, and the arch-toolbox
digest was collected out from under a rolling image. Both kept running from the
local copy while every fresh install failed.

A GitHub release is not a published image: the release can land hours before the
registry has the tag. That case is reported separately — the tag is checked in
the registry before an update is called available.

A sidecar follows the version the app's own compose validates, not its own
upstream — the Postgres in immich's compose moves when immich moves it:

```ini
`upstream`
immich-postgres = compose:immich-app/immich:docker/docker-compose.yml
authentik-postgres = compose:https://goauthentik.io/docker-compose.yml
```

The compose is read at the version the main unit is pinned at, which is the one
you would be going to. A direct URL works too, for a project that publishes its
compose on its site instead of in the repository.

When both sides pin by digest, the digests are what get compared — a tag like
immich's `valkey:9` reads the same across two releases while the image under it
changes, and comparing tags there would only ever say "up to date". When the
compose does not pin at all, that is reported as such instead of being called
up to date, which would be a comparison that never happened.

An image that does not version by GitHub release — a distro tag, a project
that only publishes git tags, an image versioned apart from its repository —
compares against the registry instead:

```ini
`upstream`
netbootxyz = registry
```

It lists the registry's tags and takes the newest one shaped like ours: with
`1.30.4-alpine` installed the candidates are `\d+.\d+.\d+-alpine`, so `-perl`
and `latest` never win.

A pattern after the colon narrows that list where the shape alone cannot —
nginx keeps stable on even minors and mainline on odd, and publishes `-alpine`
for both:

```ini
`upstream`
nginx = registry:^1\.\d*[02468]\.\d+-alpine$
```

One value is special. `registry:latest` asks which numbered tag `latest`
currently resolves to, and compares against that. It is for a project that
numbers its prereleases too: Fedora publishes the stable release, the branched
one and rawhide side by side, all numbered, so the highest number is always the
wrong answer — `46` is byte-identical to `rawhide`, while `latest` is `44`.

```ini
`upstream`
toolbx-fedora = registry:latest
```

And `-` says there is nothing to compare at all — toolbx's Arch image publishes
only `latest`, so it is pinned by digest and no tag would answer for it.

A floating tag (`latest`, a bare major) has no version to compare, so it is
compared by digest instead: if the tag now points somewhere else than the image
on this host, it says so. That needs podman and the image already pulled.

## `qh-store`

The web panel, and the way this repository is meant to be used: `bootstrap.sh` starts it,
and install, update, back up, restore, customize and remove all happen in it. It is a layer
over `qh`: it shows the catalog (`qh --catalog`), and every action runs a `qh` command (the
dry-run plan first, then `qh <app> --apply`, also `--update` and `--remove`), plus
start/stop/restart and logs for each unit. Nothing in it is a second implementation, so what
the terminal does and what the panel does cannot disagree.

Deleting data is in the panel too, behind the same guard as a restore: the **Remove** form has
"Also delete the data, the secrets and the .env", which asks for the service's name typed, and
`qh` asks it again on its own. **Settings** (the header) holds how the apps are reached, in two steps with one **Save**: the tailnet (none, Tailscale or Headscale, `qh --network`; with Tailscale missing from the host, an **Install Tailscale** button opens the server console and runs `install-tailscale.sh`, which prints each command and asks before using `sudo`: the package manager of the distro, or `transactional-update` plus a reboot you do yourself on an immutable host; `bootstrap.sh` offers the same)
and then where the apps are (the tailnet, the tailnet and the local network, or the local network, `qh --set-access`), which depends on the first (with no tailnet the local network is the only way; with one, local-only is not on offer) and shows which installed services do not follow it, with a
button that applies it to them (an update each). **Open** follows the mode an app is in (the rule, or its own exception): only the tailnet's address, only the local one, or, with **both**, a pill whose menu goes to either. The network a mode leaves out is never a way in (the LAN port is closed with the tailnet only), so an app with no address on its own network has no Open button, and the Web UI shows one row, for that network. **Update all**, in My apps, takes every service
that has something to take, one after the other: a failure does not stop the rest, and the job
says at the end that one failed.
Each installed unit shows its tag next to the project's latest release
(`qh-updates --host`, cached on disk for a day, and re-asked only for the
service an install, update or remove just touched; **Check now** forces it), so
you can see what is behind without this repository having to be bumped first.
**Update to X** takes the new release. For an app whose version is not in the
repository (see [auto-update](./auto-update.md)) that is `qh <app> --update --latest
--apply`: the new tag is pinned in the host's drop-in and nothing is left to commit. For an
image that still has its tag in the unit (a sidecar, a digest) it is `qh-updates <app>
--bump --apply` for that one service (its `Image=`, in the clone the store
runs from), then `qh <app> --update --apply`, and the change stays in git for you to review
and commit. A major is held back both ways.
There is one update button, and it shows up only when there is something to
update, and clicking it runs the update right away, with no plan and no
confirmation. While it runs, the panel shows every GitHub release between the
installed tag and upstream's (prereleases left out). Remove and restore still
show a plan and ask first, because they touch data. **Login** shows the credential named in `login` of `app.json`, the
same one `qh` prints after an install. **Backups** runs `qh --backup` into
`~/.local/share/quadlet-homelab/backups`, lists the archives, and lets you
download them or upload one back. A restore runs `qh --restore`, and you have to
type the service name first, the same as in the terminal.
A service that keeps data also gets a **Back up first** box next to Update (remembered
in the browser, off by default): the update then runs after a `qh --backup`, chained, so a
backup that fails stops the update before it changes anything. The backup is the cold one
(it stops the service for a moment), so it costs a short outage.
What the terminal would ask during an install, the form asks first: `manual`
secrets and unset `vars`. They are stored with the same functions and the
same `validate` check that `qh` uses.

**Configure** edits the service's `.env`, the file `qh` installed from
`.env.example`. An optional setting ships commented out: ticking it turns it on,
and unticking an active one comments it out again. Only keys the file already
names are accepted, a value is a single line, and the previous file is kept as
`<name>.env.bak` (mode 0600). Saving restarts the units that read the file with
`try-restart`, so a stopped service stays stopped. Keys that look like
credentials are password fields.

The comment right above a setting is its help: the panel shows it behind a "?" button beside the variable. It is written once per
language, `# en: …` and `# pt: …` (a tag runs over the comment lines that follow it, up to the next tag or a blank line), and the panel shows
the one of its own language. `check.py` refuses a commented setting that lacks either.

A setting can say what it holds with a `# type:` line among the comments right above
it in the `.env.example`: `number`, `bool`, `email`, `url`, `ip` or `password`
(plain text when there is none). The form then shows the right box — a number field, a
checkbox that writes the file's own style (`Y`/`N`, `yes`/`no`, `1`/`0`, `true`/`false`),
a masked field — and the server refuses a value that is not one. An empty value is never
refused: it means unset. `check.py` fails an unknown type, a hint with no setting under
it, and an example value that is not of its type. Only declare `bool` where the app takes
nothing else (`GPU=Y` also takes `intel` or `nvidia`, so it stays text).
```
# How many cores the VM gets.
# type: number
CPU_CORES=2
```

The panel also shows CPU, memory and disk, and the architectures the images are
built for, with a warning when the host's is not among them. CPU and memory are
read from `/proc` and cgroupfs, because `podman stats` answers 0B of memory for
rootless containers here (the memory controller is not delegated to the user's
cgroup); memory is resident size, which counts a page shared between a
container's processes once per process, so it is a size to compare, not an
accounting. Disk is `podman unshare du` over the volumes `qh --backup` would
pack, never a shared media root, and is cached for ten minutes. Architectures
come from the image's registry manifest and are cached for a week.

The page has two screens, as CasaOS does. **My apps** is what is installed, as
tiles with the state, the version badge and CPU and memory: a tile opens the app
in a new tab when it has a single address, and the gear beside it manages the
service. An app with several web UIs (the media stack) or none has no single
place to go, so its tile opens the panel. **Store** is the whole catalog, with
search and a side bar of the awesome-selfhosted groups, categories and kinds, with their icons (a group folds open to its categories, a category with kinds has an arrow for them, each with its
count; the groups left open are remembered; on a phone they become chips), and marks what is already installed. **My apps** filters by
the same groups and categories in the title. The screen is kept
in the URL (`#apps` or `#store`), so a reload or a bookmark lands on the same
one; with nothing installed yet it opens on the Store.

It runs on the host as a systemd `--user` service, not as a Quadlet. Its job is
driving systemd and podman as you, so a container would need your home, your
podman socket and your systemd bus. That is the same access, just less obvious.
For the same reason the unit has no `NoNewPrivileges=`: rootless podman needs
the setuid `newuidmap`.

`bootstrap.sh` installs and starts it: it copies the unit to `~/.config/systemd/user/`, asks once
where the panel will be opened from (writing `QH_STORE_LISTEN` into a drop-in for the local
network or the tailnet), starts it, and prints the address, where you make your account. A re-run keeps
the answer, restarts the panel on the new code, and prints them again. `NO_PANEL=1` skips all of
it. The unit starts `~/.local/bin/qh-store`, the link `bootstrap.sh` creates. By hand:

```bash
systemctl --user enable --now ~/quadlet-homelab/store/qh-store.service
```

**The login is a user name and a password.** The first visit asks you to make the account (so do it right after installing: until
then, whoever reaches the address first can). After that the panel signs in with the name and the password, keeps you signed in
for 30 days (a signed cookie, `HttpOnly`, `SameSite=Strict`, and `Secure` behind an https proxy) and has a **Settings → Account**
card to change the password, make the other accounts (they are all equals: each one runs the panel), reset another account's
password and sign out. The passwords are stored hashed with scrypt in `~/.config/quadlet-homelab/store-users.json` (mode 0600), and
a new password ends the sessions of the old one. **There is no token to type.** The file `store-token` is only the secret the
session cookies are signed with: deleting it signs everyone out. A lost password is reset from a terminal on the host, which is
the proof that you own it: `qh-store --set-user NAME` makes the account or resets its password.

**Two-factor sign-in (TOTP)** is optional, per account, in **Settings → Account**: the panel shows a QR code (made by `qrmini.py`, a
small stdlib encoder checked against `qrencode`) and the key for an authenticator app (Aegis, Google Authenticator, Bitwarden…), asks for
a code to prove the app has it, and then shows **eight recovery codes**, once. From then on the password is only half of the sign-in: the
panel asks for the 6-digit code (RFC 6238, 30 s, one step of clock drift allowed, each code works once) or a recovery code, which also
works once. Five wrong attempts lock the account for five minutes. Turning it on or off ends the other sessions of the account, and
turning it off asks for the password and a code. A new password keeps the two-factor of the account. If the phone is lost and the
recovery codes too, another account removes it (Settings → Account), or a terminal on the host does: `qh-store --reset-2fa NAME`.

Each installed service has an **Access** picker: follow the rule, local
network, tailnet, or both. Picking one saves an exception
(`qh --set-access MODE APP`) and applies it with `--update`. Installing a
service whose network belongs to one that is not installed (tsdproxy, for 80 of
the 83) installs that one first, asking its questions in the same form.

It listens on `127.0.0.1:8484`, so only this machine can reach it. Use
`ssh -L 8484:127.0.0.1:8484 <host>` to open it from another computer. To reach
it from the tailnet as well, give it the host's tailnet address too
(comma-separated addresses, each its own listener; `0.0.0.0` would add the LAN)
and publish it through tsdproxy's `lists.yaml`, the same way as Cockpit. The
entry ships commented out in `apps/tsdproxy/config/lists.yaml`:

```bash
systemctl --user edit qh-store      # [Service]  Environment=QH_STORE_LISTEN=127.0.0.1:8484,<tailscale-ip>:8484
```

```yaml
qh-store:
  ports:
    443/https:
      targets:
        - http://<tailscale-ip>:8484
```

**History** (the **Operations** tab of the Records page, and the **History** tab in each app's window) lists every action the
store ran — install, update, remove, backup, restore, access, settings, and
start/stop/restart — with when, how it ended, how long it took and its output.
It is one line of JSON per action in
`~/.local/share/quadlet-homelab/store-history.jsonl` (mode 0600): the output
keeps only its last 20 000 characters, the login credentials `qh` prints after
an install are masked as `***`, and the file is cut to its newest half when it
passes 2 MB. "From" is the address the store saw; behind tsdproxy that is the
proxy's, whichever account signed in. A click on a line opens its output in the same viewer the logs use
(search, level filter, download).

**Records** (the sidebar; it replaced the separate Logs page and the History window) is one page with four tabs: **Logs** (the
stream of a source: an app, the panel `qh-store`, the whole user journal `system`, or any container of the host that is not the
repository's, as `ctr:<name>`, read with `podman logs -f`), **Operations** (the history above, filterable by app), **Events**
(what the containers did in the last hour, the full list behind the *Activity* card of Metrics) and the **Server console**. An
app's window has the same three views as tabs (Console, Logs, History). The Storage page opens Records on a container's log.

Each panel also links to the project, its documentation and issues, its
releases, the image's page on its registry, and this repository's recipe. The
project's repository is shown only where something says which it is —
`app.json `upstream``, or an image on `ghcr.io`/`lscr.io` — and never guessed
from a Docker Hub name, which would give a link to a 404. Where the image's path
is not the repository's (netbootxyz's image is built from another repository),
`source` (an https URL) (or a full https URL) says which it is; **Issues** and
**Releases** follow from it, for GitHub, GitLab and Codeberg. **Documentation** is
read from the `[Official documentation](...)` link in each service README's
Credits, so it is written down once, by a person, and a link that only points back
to the repository is left out. Every one of these was checked to answer when it was
added; `check.py` does not fetch them, so a link can still go stale.

The logo and the screenshots are files in the app's own folder, `icon.svg` and `screenshots/1.png`,
`2.png`…, and the store serves them itself (`/assets/<app>/...`, behind the login, so the browser never
asks another host and nothing outside sees which apps you look at). `check.py` wants a logo (`.svg`,
`.png`, `.webp` or `.jpg`, up to 512 KB) and holds the screenshots to at most six images of up to 1 MB. A few
services carry screenshots; the rest have none until someone adds an image worth showing.

A service that is discontinued — archived upstream, or with its pinned image gone
from the registry — is marked in the same file:

```json
"deprecated": "Archived upstream on 2026-03-01; no release since 1.4.2."
```

The store shows a "discontinued" badge with the reason and offers no install
for it, and the server refuses one too. A service already installed stays
manageable, since removing it is the likeliest next step. `qh` warns before
installing it, and `qh --all` leaves it out; naming it still installs, because
the warning is not a ban. `deprecated_pt` is optional, and the English reason
stands in without it. `check.py` wants one plain line of at most 300 characters.
It is a decision a person writes down: nothing marks a service by itself.

**Console**: a Console button on a running unit opens a shell inside its container (`podman exec
-it`, bash when the image has it, else sh) over a WebSocket, written with the standard library only
(`wsterm.py`: the handshake, text frames, ping/pong, close, and a pty). Whoever signs in to the panel
already controls every service, so this adds no power, but it is a shell, so: the browser's `Origin`
must be this server's own (a WebSocket cannot carry the `X-QH-Store` header, and the cookie is
`SameSite=Strict`), at most four consoles are open, one idle for 15 minutes is closed, one open for 2 hours is closed whatever is typed, and each
session is a line in the history with its transcript (what the console printed, so what you typed as echo too; the last 20,000 characters, `password:`-style lines masked, the file private to you). The page keeps the screen itself and understands what a shell with
`TERM=dumb` sends (line breaks, backspace, tab; colours are dropped), so full-screen programs (vim,
top) do not work. Closing the tab ends the session politely (Ctrl-C, `exit`) and, if the shell
ignores that, kills everything started in it by an environment marker: closing the local
`podman exec` alone leaves the container's shell running.

**Live logs**: the Logs button on a unit opens its last 200 lines and then follows them as they
arrive (`journalctl -f`, sent as Server-Sent Events), with a box that filters the lines as you type
(case-insensitive, over the last 5000 received) and a "follow" tick that keeps the view at the end.
Closing the panel or opening another log ends the stream, and the server kills the `journalctl`
when the browser goes away (a heartbeat every 15 s notices a closed tab on a quiet journal). At most
eight streams are open at once.

The same log is also a page of its own, **Logs** in the sidebar: the source is chosen on top (the panel's own journal,
`qh-store`; the whole user journal, `system`; or any installed app), with the filters All / Info / Errors (the level is read from
the words of each line; Errors includes warnings), the search box, pause, clear, download as `.log` and a count of lines shown
against lines received. The stream stays open only while the page is. In an app's window, the **Console** and **Logs** are two
tabs, and changing tab ends the other one's stream or session. The Logs page has a second tab, **Server console**: a shell on the
server itself (`/api/shell?unit=host`, `sh`/`bash` as the panel's user, no container), under the same rules as the app console
(own Origin only, four sessions at most, closed after 15 minutes idle or 2 hours open, each one a line in the history under `host`, with its transcript). The server accepts only those two special sources and real units.

**Filters and summary** in My apps: under the tabs, "All", "With updates" and "With problems" are
buttons that carry their counts, and one line says how many apps are running, stopped or paused. A
service has an update when a newer release exists upstream or the repository changed since it was
installed; a problem is whatever the badge shows in red (a unit that failed, a restart loop, an
unhealthy container, an image that is gone). Clicking the active filter again clears it, and so does
switching tab; the search box works on top of it.

**Failure state** on the card: a unit that systemd restarted, that failed, or that is waiting to
be restarted shows a red "restart loop (7×)" or "failed (exit 125)" badge, or a yellow "restarted
2×" once it recovered, with the details on hover and in the panel: restarts, exit code, result and
the time of the last failure. It comes from one `systemctl show` for all the units (`NRestarts`,
`ExecMainStatus`, `Result`, `ExecMainExitTimestamp`) and is in `qh --catalog` as `failure`. A
service stopped on purpose never shows it.

**Play, pause and stop** (▶ ⏸ ■ on each installed app, in My apps and in its panel) act on the
whole service. Play starts what is not running and thaws what is paused; pause freezes the running
containers with `podman pause` (the units stay `active` for systemd, the app shows "paused" and its
memory stays allocated), and a reboot brings the app back running, since the processes were
never saved; stop stops every unit of the service together (thawing a frozen one first, as it
ignores SIGTERM) and **masks** them (`systemctl --user mask --now`), which is what survives a
reboot: the units are wanted by `default.target`, so a plain stop is undone at the next boot. Play
unmasks, then starts. A masked service shows as "stopped", not as a problem; `qh --update` pulls
the new image and skips the restart (and says so), and `qh --remove` lifts the mask so the name can
be installed again. Masking is not enable/disable (rule 4): the generated unit keeps its own
`[Install]`. Each button is enabled only where it does something. They run
as jobs, so they appear in the history.

**Storage** (the sidebar) also shows **Space per app**, in its chart: what each installed app's data takes on disk, largest first, with a
total (`podman unshare du`, because the files a container wrote belong to a subuid a plain `du` cannot read). Only the
folders under `volumes/` count: a folder of yours, such as the media root, is not the app's. It is computed on opening
and kept five minutes; **Recalculate** forces it.

**Storage** (the sidebar, and a hint after an update) lists what Podman keeps
that nothing uses: images, networks and volumes, with the space the images take
("up to": layers are shared). Every update leaves the previous image behind. "Unused"
is stricter than `podman image prune -a`: an image is kept if a container uses it
**or an installed unit asks for it in `Image=`**, so a stopped service is not pulled
again at its next start. A network is kept if it is the default, used, or declared by a
`.network` file; a volume only when no container mounts it and no `.volume` file
declares it. Deleting asks twice, and volumes (data) want the word typed. The same from
a terminal: `python3 resources.py` to see, `prune images|networks|volumes --apply` to do.

**Minimum Podman**: 5.4.2 for every service (rule 23). `"min_podman": "6.1"` raises that floor for a
service that uses a Quadlet key that arrived later (`ImageVolume=`, 6.1; `Umask=` and `SetMountsDependency=`,
6.2), and the store and `qh --catalog` carry the number. `qh` **refuses** to install or update on an older
host and says why (`podman_too_old` in the catalog, shown in the panel before the install). `QH_PODMAN_VERSION`
overrides what the host reports.

**Customize before installing**: an app that is not installed has a Customize button beside Install.
The form is the same, but it works on the unit as `qh` would write it (the repository's, rendered
for the access rule in force); **Keep for the install** checks the choice with the same rules and
the same Quadlet generator, remembers it, and the install carries it: it is validated again when
the install starts (a bad one refuses the install before anything runs) and written into the drop-in
right after the unit exists, with the same rollback if the service does not come up. Only an install
takes one, and only for units of that app; nothing is written to the host until then.

**Your own lines** (Advanced, in the same sheet) are a second drop-in, `<unit>.container.d/60-custom.conf`, written by hand: Quadlet lines
of the person's own that win over the mode's (`20-options.conf`) and the form's (`50-store.conf`), and that an update never touches. They
are reviewed before saving (only `[Unit]`, `[Container]`, `[Service]` and `[Install]`; `Image=`, `AutoUpdate=` and `ContainerName=` are refused;
the host's Quadlet generator checks the result; a risky line needs a yes), saved with the install when the sheet is opened before it, and at
once on an installed app (a restart that does not come up goes back to the previous lines). An empty text removes the file. It lives on the
host only: nothing in the repository changes.

**Customize** changes an installed service without touching the repository's
unit: ports, volumes, extra variables, devices, extra capabilities and the
restart policy, laid out like the form CasaOS has for an app. The change is a
Quadlet drop-in, `<unit>.container.d/50-store.conf`, beside the unit. `qh
--update` leaves it alone and says so (and says it too when the unit changed
under a customization that resets a list, since that hides what is new),
`qh --status` marks the service, and `qh --remove` takes it away with the unit.
The **Container image** and its **version (tag)** are the first two fields, both editable: the tag opens with the latest version and has a list of the 15 newest
the registry publishes (release-shaped tags only, `/api/tags`), and takes anything you type; the version it opens with is not a change. Left as it was they write nothing, so
the version `qh` pins on the host stays what it is; changed, they write `Image=` in the same drop-in, which wins over the pin
(`10-image.conf`). A tag or a digest is required, as in rule 9: `latest` is not accepted.
On the sheet of an **install** (before the app exists), the **Environment variables** section comes with the variables of the `.env` the
install is about to write **already filled in**, from the app's `.env.example`: the name is fixed (marked `.env`), the value is yours to change. A
changed value is written into that `.env` right after the install (the job prints `written in the .env: KEY=value`), not into the unit, so
Configure and the file stay the one place the app reads them from; an untouched one is left as the example has it. Only active, non-secret
lines are shown: a password or token is not (they have their own prompts), nor a value the install fills in itself (`${TAILNET}`). **The global variable is shown as the variable**, the way CasaOS shows `TZ: $TZ`: the example says `TZ=${TZ}`, the
field holds `${TZ}`, and beside it, in grey, what the install will write (`→ Europe/Lisbon`). Writing another value in the field gives that one app a
value of its own (a literal; a `${...}` is refused). What you add as an extra variable below still goes into the unit. The server refuses a key the example does not
have, a value with a line break, or one over 500 characters. An installed app does not show this block: its own `.env` is under Configure.

The **Network** is a drop-down of the networks that make sense for the unit (the one it joins is chosen): its own, the tailnet proxy's (`tsdproxy-net`) any the repository does not own (yours), and **Local network (Podman default)**, which writes only a reset of `Network=` so the container sits on Podman's own network and is reached through the ports it publishes (the access rule has to be local or both). The private networks of other stacks are not offered, since joining one would put the container beside another app's database; changing it writes `Network=`
(after a reset of the list) in the same drop-in, with a warning that leaving the tsdproxy network ends the tailnet address.
The Network field is also a **combo, like the version's**: besides picking from the list you can **write a name**, and a new network
is made for it. The name is lowercase letters, digits, `-`, `_` and `.` (up to 61), and not one of Podman's own words (`podman`,
`host`, `none`, `bridge`, `pasta`, `slirp4netns`, `default`); the form adds `.network`. Applying writes a Quadlet unit
`<name>.network` (with `NetworkName=<name>`) beside the others in `~/.config/containers/systemd/`, before the drop-in that points the app at it, so
the generator and systemd create the network when the unit restarts. The preview shows the generator's check with that unit in place. If
the service does not come up and the change is rolled back, the unit made for it is removed too. Reverting the customization leaves
the network unit (it may be in use by something else; delete it by hand, or from Storage once nothing uses it). A network can be
made this way only for an **installed** unit: before an install the field says so.

The top of the app's own tab is **Appearance**, about the app and not a unit, kept in `store-apps.json` and `icons/` beside the
panel's own settings (so an update of the repository never loses it): the **title** the app shows; its **icon**, in a field that
holds the address the icon comes from (the manifest's own at first), which you can replace with an `https://` address (fetched by
the server, never an address inside this network, at most 1 MB) or with the path of a file inside your home folder (PNG, JPEG,
WebP, GIF or SVG, told apart by their bytes; an SVG with a script is refused), and writing the original address back restores the
original icon; the **background colour** behind the icon (a swatch and the hexadecimal beside it, or none); and the **Web UI**:
protocol, address, port and path that **Open** goes to, **one row for each network the app is on** (the tailnet's and the local
one when the access mode is both, with each default address as the hint; each part left empty follows it). With both on, **Open**
is a pill whose menu goes to either, each with its own Web UI. All of it is saved with **Save and apply**, and a sheet where only the
appearance changed does not touch the unit. The icon is served at `/ui/icon/<app>` behind the login, with a CSP that keeps an SVG from running anything.
**Revert**, or deleting the file, goes back to the unit as published. **Preview**
shows the exact file and the `podman run` line Quadlet makes of it; **Save and
apply** writes it, restarts the service, and, if the service does not come up,
puts the previous state back and prints the last lines of its journal. **Save** only writes: the container keeps running as it was, the app shows "unapplied changes", and **Apply now** (in the sheet or the app's panel) restarts it with the same way back, while **Discard** puts the files back as they were. A whole own `.container` is written by `qh` with its restart and so does not wait. The sheet's groups are cards (a small muted title above the fields), and warnings and notes inside them are yellow or blue callouts with an icon; a required field has a red star. With saved changes waiting, the app's action bar shows **Apply now** (and **Discard**) beside Open.

Only what is new is checked, and what the unit already carries is always
accepted as it is. A new volume must sit inside `~/.config/containers/volumes`,
a folder the units already ask you for (`${MEDIA_DATA_DIR}`) or one you list in
`~/.config/quadlet-homelab/store-roots` (one path per line), and a **folder picker** (the 📁 inside
the Host field, which opens a window called *Select*, as CasaOS's does) lists exactly those folders and nothing else: by real path, so a symlink does not
lead out of them, with no hidden folders or files, and a new sub-folder can be typed (it is created
when the customization is applied). A volume's line is only **Host** and **Container**, with the ✕; its **label** (private Z, shared z, none) and
**read-only** sit behind a ⚙ on the line, which turns accent-coloured when the row is not the plain default. A port must be at
or above the unprivileged floor and free (not another unit's, not listening); a
capability must be on a short list (Podman's defaults plus `NET_RAW`,
`SYS_NICE`, `MKNOD`, `AUDIT_WRITE`); a device must exist under `/dev`. There is
no image or tag field in the form, because the version belongs to the repository (rule 9),
and no privileged switch: with a signed-in account, either would make it a shell
on your host. The `.env` file stays under **Configure**; the form edits the
`Environment=` lines. For what the form cannot say, there is the code, below.

**The `.container` as text** (Customize, section *The .container (code)*, before and after the install): the
unit as `qh` will write it, in a text box. Read it, copy it, or **change it and keep it as your own**: the whole file
is saved beside the panel's settings (`~/.config/quadlet-homelab/custom-units/<app>/<unit>.container`), and from
then on `qh` installs and updates **that** file in place of the repository's (the same name, rendered for the access
rule as any unit). The repository's file is not touched; **Back to the repository's** deletes yours and `qh` goes
back to it. An update that finds the repository's unit changed does not overwrite yours, and the plan names the file
it takes the unit from.

This is the power the form deliberately does not give, so the panel treats it with more care, not less:

- **Syntax**: the host's own Quadlet generator checks the file on a scratch copy of the repository's units. An error
  blocks saving.
- **What you added**: the panel compares with the repository's file and flags only what is new: a command run on the
  host (`ExecStart*`, `ExecStop*`), `PodmanArgs=--privileged` or any `PodmanArgs`, a capability off the short list, a
  folder of the host outside the allowed ones, `Network=host`, `UserNS=host`, `SecurityLabelDisable=true`,
  `AutoUpdate=`, a floating tag. A flag does not block, but saving needs the *I understand the risks* box.
- **If the service does not come up**, the previous `.container` is put back and the journal is printed, as in the form.
- **The form is left out for a unit you rewrite**: its changes would be measured against a file that no longer is the
  unit. Edit the code, or use the form, not both at once.
- Whoever signs in to the store can therefore make the host run any command as your user. That was already true of
  the console and of installing apps, but this is the direct way: keep the password as you keep a shell.

`qh --catalog` says which units are your own (`custom_unit`), and the action shows in the history as *own .container*.

**Limits** (memory and CPU) are offered only where they can work. Rootless, they need the user's
systemd to delegate those controllers, and where it does not, `--memory` stops the container from
starting (`memory.swap.max: no such file or directory`), which was measured on a host where only
`pids` is delegated. So the form reads the user's `cgroup.controllers` and, when it lists `memory`
and `cpu`, shows two fields: **Memory** (`Memory=512m`, `2g`) and **CPUs** (`PodmanArgs=--cpus=1.5`,
which Quadlet has no key for), written into the same drop-in and checked against the host's memory
and core count. Where the controllers are missing the fields are shown disabled, with the reason, and
the server refuses to save a limit anyway. A limit the unit itself carries is not removed from here.
It takes effect the next time the container starts. Check yours with
`cat /sys/fs/cgroup/user.slice/user-$(id -u).slice/user@$(id -u).service/cgroup.controllers`.
Delegating them is a root change that this repository does not make for you: a drop-in such as
`/etc/systemd/system/user@.service.d/delegate.conf` with `[Service]` and `Delegate=cpu cpuset io
memory pids`, then log out and in. This path was written and tested against a stand-in
`cgroup.controllers`, not on a host that delegates them.
`bootstrap.sh` offers to write that file (it asks first, default no; with no terminal it only prints the command).

The page is `store/app.js` plus `store/app-<name>.js`: the pages and dialogs used less often (Storage, Settings, Files, News, Metrics,
Logs, Backups, and the customize, environment, login, health and instance dialogs) are fetched the first time they are opened, and
`app-common.js`, which holds what two or more of them share, always comes first. They are plain scripts in one global scope: `app.js`
keeps an async stand-in with the same name for each entry function (`carrega` in `app.js` fetches the file), and the function the file
declares replaces it. The page's words are in `store/lang-<code>.js`, one file per language with the same keys: the server puts only the one in use in the page (the `qh-lang` cookie, or the browser's `Accept-Language` on a first visit), and a new string goes into both. A new function used by one of those pages goes into `app.js` like any other and is moved out by hand, or by the
same dependency analysis; a file that `app.js` waits for and that does not exist fails the `qh-store --selftest`.

`store/test/ui.js` runs the page in Node against a stand-in DOM (it loads `app.js` and the `app-*.js` files in one scope), and
`store/test/browser.js` drives a real Chromium through it (`node
store/test/browser.js <url> <credentials-file> <out-dir> [real|sandbox]`; `real` only
reads and previews, `sandbox` also applies, so point it only at a store started
with `--prefix`). Neither is in the CI, which is Python only.

Anyone with the password of an account can install and remove services as you. To revoke an account, delete it from
`store-users.json`; to sign everyone out at once, delete `store-token` and restart the service.

`qh-store --prefix /tmp/test` points it at a sandbox, like `qh --prefix`.
`qh-store --selftest` covers login, the request checks, and a full install
against a sandbox.

## `screenshots.py`

Looks for screenshots in the README of each app's `source` and, only with `--apply`, saves them as
`apps/<app>/screenshots/1.png…`. It takes only what the project hosts itself (its own repository, or GitHub's
`user-attachments`), checks each image (200, `image/png|jpeg|webp|gif`, up to 1 MB, not an icon), and by default
leaves alone an app that already has screenshots (`--app <name>` replaces them). Read the dry run before
`--apply`: it prints every address.

## Stars (`stars.py`)

The store's "Most popular" shelf and sort, and the "GitHub stars" line of an app, come from `stars.json` in the repository, which the panel only reads: it never asks GitHub. `python3 stars.py --apply` refreshes the file from each app's `source` in `app.json` (with `GITHUB_TOKEN` it uses the API, without it the repository's public page); an app it cannot read this time keeps its number, and an app whose `source` is not on GitHub has none. Run it now and then and commit the file.

The file also keeps `history`, the snapshots each refresh replaced (at most one a week, none older than 90 days). The store's **Trending this month** entry is built from it: the 30 apps that gained the most stars since the oldest snapshot within the last 30 days (at least two days back), with the gain on the app's stars line (`stars_delta` and `trending_since` in `qh --catalog`). Until there are two snapshots there is no trend, so refresh now and then.

## Alerts (`alerts.py`, in `qh-store`)

Off by default. **Settings → Alerts** takes an ntfy server, a topic and an optional token, and the store checks
every five minutes: a unit that failed, a container that is unhealthy, a unit restarting in a loop (three restarts,
the last within the hour), a new upstream release, and a disk past the chosen percentage. A backup the store ran
that failed is told at once. The same alert is not sent again within the cooldown (6 hours by default), and a
release is told once per version. The settings are in `~/.config/quadlet-homelab/alerts.json` (mode 600, it may
hold the token, which the page never receives back); what was sent and when is in
`~/.cache/quadlet-homelab/alerts-state.json`. Backups scheduled by Zerobyte are not watched.

## Server performance

The home (My apps) opens with the server at a glance: processor, memory, the disk the apps' data lives on and the
network (rate; real interfaces only, not the container bridges or the tailnet's copy of the same traffic), each with a
small history, refreshed every five seconds, pushed over `/api/stream` (Server-Sent Events; the page falls back to polling `/api/host` when the stream does not get through). There is no widgets sidebar any more.

## Files

**Files** and **Settings** are pages of their own, like Storage and Records: they open in the whole area beside the navigation (no longer in a
window over the page), with the page title above and the navigation item marked.

The panel reads the lists it repeats (images, containers, volumes, networks) from your user's Podman socket
(`podman.socket`, turned on by the `bootstrap.sh`): the same answer as the CLI without a process per read. Without the socket, or
with `QH_NO_PODMAN_SOCKET=1`, it falls back to the CLI. It only reads; the socket is never mounted in a container.

`python3 store.py --bench` times what asks Podman (images, containers, volumes, resources; cold and warm), weighs the page
files with and without gzip and prints the memory of the process: the ruler to run before and after a change to the panel.

**Storage** also lists the disks of the host, read only: each block device with its type (NVMe, SSD, HDD, USB), model,
size and partitions, the mount point and free space of what is mounted, and the network shares (NFS, SMB). It reads `/sys`
and `/proc/mounts` and runs nothing (`/api/disks`).

**Files** (the navigation, and a button in each app that keeps data) is a file manager for the folders of your apps, the
way CasaOS and ZimaOS have one: apps first, then their volumes and folders (the directories under
`~/.config/containers/volumes/`), plus the folders you chose for what the apps share (`@MEDIA_DATA_DIR`, the
recordings), when they exist.

- **Look:** a window with the places on the left (each app with its logo, then your own folders), breadcrumbs, a list
  with size and date or a grid of icons (the choice is kept in the browser), an icon by kind of file, a text file previewed (first 256 KB), an image shown, any file
  downloaded.
- **Change:** **Upload** (the button, or drop files on the window; a name already there is kept and the new one becomes
  `name (1)`, and a cut upload leaves nothing), **New folder**, **Rename**, **Copy / Cut / Paste** (across folders and
  apps), **Delete** (asked twice) and an editor for a whole text file. Select with the checkboxes; the actions follow
  the selection.
- **Search, move, zip:** the search box finds names under the folder (all volumes at the app level; up to 200 hits);
  drag files onto a folder to move them; **Zip** downloads the selection as one archive (up to 4 GiB).
- **Limits and lock:** an upload over 8 GiB (`QH_FILES_UPLOAD_MAX`) or that would leave under 512 MiB free is refused;
  delete, cut and rename are refused while the app runs (stop it first). Upload, copy and edit stay open.
- **Ownership:** what is created takes the owner of the folder it lands in, so the app that owns that folder can read
  it back. The work runs in `podman unshare`, where the files a container wrote, which belong to a subuid, can be
  read and written at all (`hostctl.py fs-*`).

What holds it inside the app's folders:

- **Only the volumes**: a path is `app/volume/folder/...` and the volume must be one the app's units mount (or an
  `@NAME` folder from the variables the installed apps use). The rest of the home is not reachable.
- **No links**: a container can leave a symlink to `/etc/passwd` in its data, and inside `podman unshare` that would
  reach the host's own files. A link anywhere on the path is refused and shown as a link; it is never followed or
  written through. A link can be renamed, copied as a link and deleted (the link goes, its target stays).
- **Regular files only**: a fifo or a device is refused, so a read cannot hang.
- **The units and the `.env` files, read only:** `Units (systemd)` and `Variáveis (.env)` (`@systemd`, `@env`) show
  `~/.config/containers/systemd` and `env` to look at and download, never to change: a unit is code that runs as you, and
  editing one freely would skip what **Customize** checks (to change a unit use Customize; a `.env`, Configure).
- **The secrets are never reachable:** `~/.config/containers/secrets` is one clear file per secret. No root can be or
  hold it, and a link into it is refused like any other.
- **The volume itself** cannot be renamed, moved or deleted from here (that is the app's removal, in the panel).

## Restart or shut down the server

**Settings → Server** has **Restart** and **Shut down**, each asking once more before it acts. The panel runs them as
your user (`systemctl reboot` / `poweroff`; polkit allows it for a logged-in user) and refuses while a job (an install,
an update) is running. After a restart the panel waits for the server to answer again and reloads by itself; after a
shutdown, only the machine's own button turns it back on.

The same section **schedules** one of them: in 15 minutes, 1 or 4 hours, or at a time of day (the next one, by the
server's clock), between a minute and a week ahead. It is a transient systemd user timer (`qh-power.timer`), one at a
time: a new schedule replaces the old, and **Cancel schedule** stops it. The state is `~/.config/quadlet-homelab/power.json`.
Unlike the immediate action, a scheduled one does not wait for a running job.

## Following an install or an update

An install, an update, a backup, a restore or a removal shows its **progress** in the app's panel while it runs (and in the
window of *Update all* and of a migration): the plan as a list of steps with a bar, each one ✓ done, ▶ under way (with
its own clock), ○ waiting or ✗ failed, the total time, and the log below, open and following the output. A long step says
what it waits for: the health wait prints `… homebox: waiting for it to be healthy (30s / 120s)` every 10 s.

It is what `qh` itself prints: the plan (`  -> step`), then `[n/N] step` **just before** each step runs, which the panel reads as
it arrives. Two things made this invisible before: the panel started `qh` with its output on a pipe, which Python buffers in
blocks (the whole progress arrived at the end), so the job now runs with `PYTHONUNBUFFERED=1`; and the steps were not announced.
A job with several plans (*Update all*) starts a new list at each one.

**The receipt.** Under each step that finished, `qh` prints how long it took, on a line of its own: `      (0.4s)`, `      (<0.1s)`,
`      (12s)` or `      (2min 5s)` (six spaces, no words, so it reads the same in every language; `step_receipt` in `install.py`). The
panel reads that exact shape and shows the time beside the ✓ of the step; the step under way shows a clock instead. The line is
in the log too, so a terminal run, the history and a window opened later all say the same. A step that failed prints no receipt.

The progress is the **steps** with the **output under them**, always: there is no *Steps | Terminal* toggle, because a second view of
the same lines would say it twice. The output is the terminal (the plain text `qh` prints, following it as it arrives), in the panel
(*What was done*, open while it runs), in the install window, and in the window of *Update all*, of the rule and of a migration.

**Installing** has a window of its own: the whole bar with its percentage, every step and the console under them, and *Continue in the
background* (closing it does not stop the job; the chip in the top bar brings it back). While it runs there is also **Cancel**: the
panel sends `SIGINT` to `qh` and to what it started (the Ctrl+C of the terminal, `POST /api/job/<id>/cancel`, install jobs only), and then
runs `qh <app> --remove` so that what the install had already put in place (units, the `.env`) goes back out. The data and the secrets
are not touched. The window says *Install cancelled*, and the history keeps the run.

While **anything** runs on the server (an install, an update, a backup, a removal, a start or a stop, whoever began it and whether or not
a window is open), a **badge at the foot of the page** says so: what, on which app, the step it is on and for how long
(`Installing Copyparty… · 3/8 Restart copyparty · 41s`). A click brings the job's window back; when it ends the badge goes away and the
list is read again. It is fed by `/api/jobs/active`, which now also carries the time the job began and its last `[n/N]` step.

A job that goes over **several apps** (*Update all*, and *Apply to the installed* in Settings) also has a **bar for the whole run** above the
steps of the app in turn: `App 3 of 11 · jellyfin`, moving with each app and, inside the current one, with its steps. It is fed by a
`=== [i/N] app ===` line that the server prints before each app.

## Design: the tokens and the bar

How the panel looks, the tokens in `store/style.css` and the accessibility bar are in [`design.md`](./design.md). `design-audit` (a mode of
`store/test/browser.js`, read only) opens every page in both themes and fails when a text pair is under 4.5:1, text is under 12 px, a target is under
24 px or a control has no name.

## The global variable in `.env.example`

An `.env.example` can name **`${TZ}`**, the way CasaOS's `TZ: $TZ` does, instead of a zone written in by hand. `qh` replaces it while it writes the env
file (`write_example`; the plan shows `(global variables: TZ=...)`): the zone chosen in Settings, else the host's own (from `/etc/localtime`). An `.env` never
holds a reference, only the value, and only `${TZ}` in the `${NAME}` form is replaced (`<your-tailnet>` is the tailnet's own placeholder). 29 apps use it.
An installed app keeps the value its `.env` got; the zone follows a change in Settings (below).

An `.env.example` can also name **`${APP_ADDRS}`**, the address(es) clients use to reach the app (any-sync-bundle's `ANY_SYNC_BUNDLE_INIT_EXTERNAL_ADDRS`): `qh`
fills it from the access rule and the name the unit asks tsdproxy for (`app_addrs`): `<name>.<your-tailnet>.ts.net` on the tailnet, the host's address on the LAN,
both comma-separated when it is on both. The panel's custom sheet shows the resolved value, not the placeholder.

`PUID` and `PGID` are **not** global variables, on purpose. Podman and Quadlet do not read them: they belong to the image's entrypoint (the linuxserver.io
images), and in rootless Podman they are ids **inside** the container, where the host user is root unless the unit asks for `UserNS=keep-id`. They are a number
the app's own example says (`1000`), not something one value for every app could stand for.

## The time zone of the apps

One **global** zone, chosen in **Settings, Time zone of the apps**. It is kept in two places, so nothing contradicts it:

- **A Podman default for every container of the user:** `qh --set-tz ZONE` writes `~/.config/quadlet-homelab/tz` (the choice) and
  `~/.config/containers/containers.conf.d/50-qh-timezone.conf`:

  ```ini
  [containers]
  tz = "Europe/Lisbon"
  env = ["TZ=Europe/Lisbon"]
  ```

  `tz` sets the container's `/etc/localtime` (it works even in an image with no `tzdata`, which `TZ` alone does not), and `env` sets `TZ` for
  the apps that read the variable. It reaches **every container of your user, those outside qh included**, at its next start.
- **The apps' env files:** saving a zone also rewrites the `TZ=` line in the `.env` of every installed app that **was following** the zone: the one
  that holds the previous global zone, the repository's old default (`America/Sao_Paulo`) or the host's own zone (what a new install got while none was chosen). So Configure shows the
  real zone, and the `.env` agrees with the container. An app whose `.env` holds **any other zone** has one of its own and keeps it: the page lists
  those apps ("another zone in the .env, kept as it is"), and `qh --tz` too. To make one follow the global zone, change its `TZ` under Configure.

**Changing the zone is saving it** (`qh --set-tz`, which prints each `.env` it changed): the env files are right at once, and each container
takes the zone at its next start (an update, a restart, a boot).

- **Restart the apps now** (`qh --apply-tz --apply`; without `--apply` it shows the plan) is the optional push: it restarts every
  app that is **running** (a stopped one stays stopped), so the zone is in effect at once. It is a job like the others (a header and a
  bar for each app, the time of each step).
- A **new install** writes the zone into the env file it creates: the example says `TZ=${TZ}` and the install fills the variable in with the zone chosen
  here (else the host's own). The install sheet shows the variable and what it resolves to; another value gives that one app a zone of its own.
- The field takes any IANA zone the host knows (`/usr/share/zoneinfo`; a name that is not one is refused). Its list is **short and
  searchable**, not the 490 names at once: opened, it offers the server's own zone (`/etc/localtime`, marked) and a handful of common
  ones; typing narrows it (`sao` finds `America/Sao_Paulo`, `lis` finds `Europe/Lisbon`, at most 60 shown, scrolling), and Enter takes the
  first match. **Remove the global zone** deletes both files and leaves each app's `.env` as it is.

## Not blinking on a reload

Two things made the page look like it re-checked everything: the **catalog** (`qh --catalog`, a process that reads all 96
manifests) takes over a second and was asked again on each load, and the page kept nothing, so a reload showed an empty grid,
no recent apps and no numbers until the answers came back.

- **Server:** the answers that cost a process or several `podman` calls are kept for a short time (`cached` in `store.py`): the
  catalog 15 s, the events 10 s, the unused resources 20 s. Any POST, and the end of any job (before its exit code is published),
  drops them all, so the page that asks right after an action gets the new state. A change made from a terminal shows when
  the time runs out. The catalog goes from ~1.2 s to ~20 ms.
- **Page:** the last answers (catalog, update marks, host numbers, per-app measures, events, stack, unused images) are kept in
  the browser (`localStorage`, keys `qh-c:*`) and painted **before anything is asked**; the page then asks again and redraws
  only what changed. A reload shows the grid at once instead of after ~1.3 s.
- **Not redrawn when nothing changed:** the same catalog or update list leaves the grid as it is (so the icons do not reload); the
  five-second reading of the host redraws only the four numbers, not the recent apps; Storage, Operations and Events show what
  they had while the new answer comes.

## Storage: the disk at a glance

**Storage** in the sidebar is where the disk is seen and cleaned (it replaced the Resources window). Four counters (images, unused images, volumes, unused volumes), a
chart of what takes the disk (by image, or by app: its data under `volumes/` plus its share of the images it uses, a shared image
split among its users) and six tabs: active images, unused images, active volumes, unused volumes, **unused networks** and
**containers**, with a search box. An image row has every tag, the short id, the size, the date and the apps that use it; its
**Details** show the `org.opencontainers.image.version` and `revision` labels and the layers, and **Delete** (only for an image
that nothing uses and no installed unit asks for; the id is checked again on the server) removes it. The three "unused" tabs end
in **Delete all** (`/api/prune`, asked twice; for volumes, which are data, also the word `volumes` typed).

Every table can be **sorted**: a click on a column header orders by it (by name, id, size, date, who uses it, status), a second
click reverses it, and the header shows ▲ or ▼. The choice is kept per table while the page is open; the images start by size,
largest first. A row with no value in that column goes last, in either direction.

The containers tab lists **every container of the host** (`podman ps -a`), not only the ones of the catalog, each marked as the
repository's (with a link to its app) or external (a project of your own, a leftover). An external one can be read (logs) and
started or stopped; removing it needs the container stopped (the button is locked while it runs) and its name typed. **Logs, Start /
Stop and Remove are on every row.** On a container of the repository they go through the app: Start and Stop through the unit
(`systemctl`, since a plain `podman stop` would be undone by the restart policy), and **Remove…** opens the app's own removal, with
its confirmation and what to do with the data. The API still refuses `/api/containers/action` on a container of the repository. The API: `/api/containers`, `/api/containers/logs?name=`, `/api/containers/action`
(`start`, `stop`, `remove`, as a job, so it shows in the history), `/api/volumes`.

## The Home: the host, and what happened

The Home of My apps keeps the four numbers (processor, memory, disk, network) and the recent apps. The cards for the state of the
server live on their own page, **Metrics** in the sidebar, read from
`/proc` and `/sys` (`/api/host`, a few small files, no cost) and from Podman:

- **What happened in the last hour** (`/api/events`, `podman events --since 1h`): one line for each app, the newest first, with what
  it did and how many times (`Navidrome: fell 6× (exit 1), started 6×`). Only what is news: a start, a stop, a fall with its exit code,
  a kill, an out-of-memory, a health check that failed and one that recovered. The thousands of `healthy` ticks an hour are dropped.
  A crash loop shows as one red line; a click opens the app.
- **System pressure** (PSI, `/proc/pressure`): the share of the last 10 s that something **waited** for the processor, the memory or the
  disk, with the 1-minute average. A box can sit at 30% CPU and still be slow, and this is what says so.
- **Swap**, **disk read and write** (a rate, between two readings, of the whole disks) and the **physical network** (each real
  interface, up or down, Wi-Fi, and its speed when the driver says it).
- **Top consumers** (processor and memory, from the per-app numbers the panel already polls), **expiring soon** (the apps in trial mode)
  and **unused images** (the largest, and how much they take; **Storage** is one click away).

## Ports in use, before the install

An install that publishes a port something already holds fails a minute later with "address already in use", with the app half in place.
Before it, the panel asks `/api/ports?app=`: which host ports the app would publish (with the access rule applied: with the tailnet only,
the web port is not published, so it cannot collide) and which are taken, by a listening socket (`/proc/net`) or by another app's unit. If
one is, the install stops and says which, who has it and the next free one; **Use port N** installs with that port (the unit's ports, with
that one changed, as a customization of the install), and **Install anyway** goes on. A person's own ports (from *Customize*) are not
checked: they are theirs to have chosen.

## What Podman says: health, what runs, the images

Ideas taken from cockpit-podman, kept read-only except where said. In an app's panel, each running unit has:

- **Health**: the status, the failing streak, the probe's own settings (command, interval, timeout, retries, start period,
  what it does when unhealthy), the **last runs with what each one printed** (the answer to "why is it unhealthy"), and
  **Run now** (`podman healthcheck run`). `HealthOnFailure=kill` is not part of the skeleton of rule 24: it would restart
  every service whose probe flaps under load. A unit can ask for it in *Customize → code*, and the tab says when it does.
- **Details**: what really runs, as Podman has it (`/api/runtime`): command, image and digest, user, networks with their
  addresses, published ports (usually none), mounts with read-only or read-write, the limits and permissions, the restarts,
  and the **environment variables with the values masked** (a `Secret=` of type env lands in the container's environment, and
  the ones a unit fills from a secret are marked). *Show the values* asks again with `reveal`.
- **Force stop / Force restart**, asked twice: `podman kill` (SIGKILL) first, then the unit is stopped (and stays so, as with
  Stop) or restarted. For a container that does not answer the stop; what was not written is lost.

The panel of an app also draws a short CPU and memory history while the page is open.

## An app the repository split: `qh --migrate`

`media-stack` was one folder of thirteen units sharing one data folder and one `.env`. Each is an app of its own now:
`bazarr`, `deluge`, `dispatcharr`, `downtify`, `gluetun`, `jellyfin`, `lidarr`, `navidrome`, `prowlarr`, `radarr`,
`sabnzbd`, `seerr` and `sonarr`, each with its folder, its logo, its `.env` and the unit named after it (the container
names and ports did not change). The media folder (`${MEDIA_DATA_DIR}`) is still one folder every media app reads.

A host that installed the old one has units, data and settings under names nothing in the repository owns any more,
and a new app would collide with them. The store notices (a note above *My apps*) and `qh` does the same from a
terminal:

```bash
qh --migrate media-stack            # the plan, nothing touched
qh --migrate media-stack --apply    # do it
```

For each old unit it finds: the data folder `volumes/media-stack/<name>` is **renamed** to `volumes/<name>` (nothing is
copied or deleted; a folder that already has data is left alone, and so is the old one); the shared `env/media-stack.env`
is **copied** to `env/<name>.env` for each app that read it (and the old one stays), and
`env/media-stack-gluetun.env` becomes `env/gluetun.env`; the unit is written again from the repository, for the access
rule it was installed with, under its new name, with its drop-ins (image pin, customization) moved beside it; and the old
unit goes. **What was running is stopped and started again, what was stopped stays stopped, what was stopped on purpose stays
masked.** Until it is done, installing one of the new apps is refused, saying to migrate first. History, alerts and backup
jobs that name the old units (`media-stack-*`) are not rewritten. The table of old names is `MIGRATIONS` in
[`migrate.py`](../migrate.py).

**A `windows` installed before the `variants`** is a second case of the same command: Windows used to be one app, and each
edition is now a system of its own, installed as the instance `windows-<name>` (`windows-xp`, `windows-11`...).
`qh --migrate windows` reads the edition from the install's own `.env` (`VERSION`), creates that instance, **renames** the data
folder `volumes/windows` to `volumes/windows-<name>`, moves the `.env` and the drop-ins, copies the password secret under the
instance's name (the old one stays), writes the unit with the access rule it had and removes the old one; what was running is
started again. Installing an edition while the plain `windows` is still there is refused, saying to migrate first (both would
want the same ports). Measured in a sandbox with a copy of such an install; a real Windows disk was not moved.

## What counts as an update

An installed app has an update when **either** a newer release than the one it runs exists **or** the repository's
`.container` changed after the install (what `qh --catalog` calls `drift: "changed"`, and `qh <app> --update` copies).
Both count the same: the *With update* filter, the number on it and **Update all** include the app, and its
**Update** button does it. A release says which version it goes to; a changed unit says nothing of the kind, so the
app's panel shows, above the buttons, *The .container of … changed in the repository since the install* and the
difference as a diff (red what runs now, green what the repository says) before anything is written
(`/api/drift?unit=`). The unit is compared with what `qh` would write now: the repository's, or your own
`.container` (see Customize), rendered for the access rule it was installed with.

## Quick Launch, appearance and service widgets

- **Quick Launch:** type any letter on the page (or `/`) and a search opens over it: the installed apps first, then the
  store's. Enter takes the highlighted one (opens the app, or its page in the store), and the last line searches the
  web. It does not open while you are typing in a field or with a window open.
- **Appearance** (Settings): theme (system, light, dark), accent colour (eight, all AA), card style (shadow or thin
  border), density, and a background image (PNG, JPEG or WebP up to 8 MB, with blur and a veil). It is kept on the
  server (`~/.config/quadlet-homelab/store-ui.json` and `store-bg.*`), so every browser sees the same.
- **Site monitor:** a running container whose app does not answer gets a red dot; one that answers says how fast in
  the dot's tooltip. The server asks each app's address once a minute (`/api/monitor`).
- **Service widgets** (`widgets` in `app.json`, see [manifest](./manifest.md)): numbers from inside an app on its tile
  and in its panel. The key is typed in the panel (Set up the widget) and kept in
  `~/.config/quadlet-homelab/widgets.json` (mode 600); the server calls the app, so the key never reaches the
  browser. Numbers that call for attention are coloured (inbox waiting, downloads wanted, monitors down).

## The Clean theme

The panel is a navigation on the left (My apps, Store, Metrics, Records, Storage, Files, Settings), and the page in the middle. The navigation starts open and folds to
icons (⇤), and the choice is kept. The font is Plus Jakarta Sans (OFL, served by the panel itself).

- **My apps** is a home: a greeting, four cards with the server (processor, memory, disk, network, each with its last
  readings), what you used recently, and then all your apps. An app is its icon and its name: **right-click it** (or
  press and hold on a phone) for its state, the update, Open, Manage, Customize,
  restart, pause, stop, logs and remove. A failure still shows on the tile, in words.
  An app that is **stopped or paused** has its icon in grey and half transparent (a little less when the pointer is over it).
- **Icons** sit on a squircle plate, Samsung One UI style, soft. The panel reads each logo once (its hue, whether it is a
  full square, mostly white, vivid or grey, and how much of its box it fills) and picks the plate and the size, so every
  logo weighs the same. `icon` in the app's `app.json` overrides it: `bg` (the plate's colour), `fit` and `tone`
  (`light`, `color`, `dark`, `full`), see [manifest](./manifest.md).
- **Appearance** (Settings): theme (system, light, dark), accent, card style, density, **icon size** (small, medium,
  large), **background** (flat, or with depth and colour), and a background image.

### Private image registries

**Settings → Image registries** logs Podman in to a registry that needs an account (a private image on GitHub, GitLab or Docker Hub): the address, a user and a password or token. The login is kept by Podman in `~/.config/containers/auth.json` (mode 600), which it reads for every pull, so a unit that names a private image can be installed and updated. The list shows the address and the user, never the password; **Log out** removes the entry.


### The log view of an app

Above the lines of an app's log, four tiles show its CPU, memory and network in and out (a line each, read every three seconds). The bar has a search, a **Streams** menu (STDOUT and STDERR: the journal keeps a container's stderr as priority 3 and its stdout as 6), a **Levels** menu (debug, error, fatal, info, trace, unknown, warn, told by the words of the line), a gear with **Line wrapping**, follow, pause, clear, download and **Full screen** (Esc leaves). A container read by `podman logs` carries no stream mark, so it has no Streams menu.


### The page of an installed app

The panel of an installed app has a **side navigation**: the app's containers on top (a dot for the state, a tooltip with what each is and its image; a click opens its logs) and its pages below: Overview (four tiles with the CPU, memory and network of all its containers, then the description), Configure, Environment, Access, Data, Resources and Advanced (the last four open the Customize sheet at that section), Files, Backups and History. **Environment** has an **Edit as text** button: the whole `.env` in a box with line numbers (a `.bak` is kept; the variables show unmasked). In the sheet, the **Advanced** section has the command (`Exec=`), the init process (`RunInit=`) and the sysctls (`Sysctl=`, the namespaced ones Podman allows); **Data** tags each volume as a volume, a folder or a file and lists the last backups with a button to make one. An app can declare `scripts` in its `app.json`: they show as buttons above its console.
