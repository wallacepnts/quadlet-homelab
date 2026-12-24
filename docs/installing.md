# Installing and operating

This is the terminal: `qh`, the engine the web panel runs underneath. Day to day you use the
[panel](./tools.md#qh-store) (`bootstrap.sh` starts it), which does all of this with buttons; read
on for what each mode does, for scripting, or for when you prefer a shell. Every mode is
**dry-run by default**; `--apply` executes.

```bash
qh                                    # the services
qh traccar                            # shows what it would do
qh traccar --apply
qh traccar --update --apply           # re-copies the units, restarts, keeps data
qh traccar --reinstall --apply        # overwrites env, config and secrets
qh traccar --remove --apply           # stops it, keeps the data
qh traccar --remove --purge --apply   # + deletes volumes, secrets and env
qh traccar --backup --apply --out ~/backups
qh traccar --restore ~/backups/traccar-....tar.gz --apply
qh tsdproxy --secret authkey --apply  # a typed secret replaced (read from stdin), checked, restarted
```

A typed secret that stops working on its own (a Tailscale auth key lives 90 days) is declared in the app's `expires`
(docs/manifest.md). The panel flags the app when the far end refused the secret since the last start, or 14 days before
its end, `qh --status` prints the same warning, and the app's page has a field to paste the new one: it is checked with the app's `validate` before it is stored, a
refused value keeps the old one, and what uses the secret restarts. `--secret` is the same from the terminal.

Several at once, or `--all` for every service:

```bash
qh memos ntfy homebox --apply
qh --all --update --apply
```

One unit out of a stack — name the unit instead of the folder:

```bash
qh toolbx-ubuntu --apply
qh immich-postgres --update --apply
```

This works for install, `--reinstall` and `--update`. `--backup`, `--restore`
and `--remove` act on the whole folder's data, so they take the folder name.

## What each mode does

**`--update`** is the one you use weekly: a version bump in the repository does
not change the file already on the host, and this is what fixes it. It touches
no volume, no `.env` and no secret. A moving tag (`latest`) is always pulled; a
pinned one only when the host does not have it.

One thing it does add: a `config` file the new unit mounts and the host has never
had is created, owned by the unit's `User=`. One that is already there is never
rewritten — it is yours after the first install.

It re-copies the unit, so anything edited on the host goes away — and the plan
says so before it does, line by line:

```
  !  ntfy.container: the copy on the host differs — this rewrites it, dropping 2 line(s) of its own
       -# PublishPort left out on purpose: reached over the tailnet only
       -PidsLimit=64
```

It warns, it does not refuse: run it without `--apply` first and read, which is
the point of the dry run. Worth doing across the board with `qh --all --update`
before a round of updates, since that is where an edit made months ago and
forgotten turns up.

**A plain install over an installed service refuses** and names the two ways
forward:

```
filebrowser: already installed — 1/1 unit(s) in ~/.config/containers/systemd
  --update     re-copies the units and restarts, keeping data, env and secrets
  --reinstall  installs again, OVERWRITING env, config and secrets
```

**After a `--remove`**, installing again finds the `.env`, config and secrets
still in place and keeps them, with a warning. `--reinstall` overwrites them.

**`--backup` stops the service** before packing and starts it again. The
`.tar.gz` carries the volumes, the secrets and the `.env` — the last two are
tiny and are what makes it restorable.

**`backup.exclude`** in a service's `app.json` lists folders that rebuild
themselves (Immich's thumbnails, Jellyfin's cache), one pattern per line, matched
at any depth, so give enough of the path (`upload/thumbs`). `--backup` leaves them
out and says how much it skips; a folder this user cannot read counts as unknown
(`≥`). The restore recreates the empty volume folders, since a bind mount of a
missing directory would not start. Zerobyte's jobs read the same key.

**`--restore` is a swap, not a merge.** It deletes the volume root before
extracting, checks the archive belongs to that service, and asks for the typed
name to confirm.

## What was done

With `--apply`, the run ends with what actually ran:

```
feito: 3 instalações
  7 diretórios, 6 units e arquivos copiados, 3 volumes com dono ajustado,
  3 imagens baixadas, 3 serviços reiniciados, 1 secret criado
```

With one service the step list above already is the summary; with `--all` it is
three hundred lines and the question left is what changed.

## Status

```bash
qh --status
```

```
service                    unit       container  repo
adguardhome                failed     —          changed
filebrowser                active     healthy    changed
memos                      active     healthy    —
```

`unit` is what systemd says, `container` is what podman says — a unit can be
`active` with the app inside it dead, so the two are not the same question.
`repo` says the file here differs from the one installed, which is what
`--update` would fix. Versions are not here: that needs the network, and it is
what `qh-updates` is for. It exits non-zero when anything needs attention.
A trailing `customized` marks a service with a local customization (the store's
Customize screen, see [tools](./tools.md)); `--update` keeps it and says so.

`qh --catalog` gives the same answer as JSON, for a front end. It also includes
what the shop window needs: name, icon and description (en/pt), all read from
the README tables, the image each unit pins and the one installed, plus the category from `category` and the group above it (`category` and `group`, each `{en, pt}`), the web
addresses, and what an install has to ask for (`manual` secrets and `vars`
with their defaults). It is read-only. A front end built on it installs with
the same `qh <app> --apply`, so there is one install path, not two. Name
services to narrow it: `qh --catalog vaultwarden`, or name a category or a group (in English or Portuguese):
`qh --catalog --category Wikis`, `qh --catalog --group "Notes & knowledge"`. The answer also carries `categories`, the tree of groups
and categories with an app, in the awesome-selfhosted order, each with its count (the whole catalog, whatever the filter), and
`without_category`, how many apps have none. A category with kinds lists them in `children` (and counts them); an app in a kind has the kind as `category` and the category as `parent`; every node carries its `icon`. `--category` on a category takes its kinds too.

## The access rule

Chosen once, followed by every install and update:

```bash
qh --set-access tailnet     # local | tailnet | both
qh                          # shows the rule in force
```

| rule | tsdproxy | LAN port |
| --- | --- | --- |
| `local` | labels commented out | open |
| `tailnet` | on | **closed** |
| `both` | on | open |

`qh` reports how many installed services do not follow it, and the command
that brings them in line — a rule that only applied to the next install would
be half a rule.

The bootstrap asks for it on the first run. Until it is set, `tailnet` is the
default. Naming `--access` on a single command wins over the rule for that
command only, and changes nothing saved.

A service that should not follow the rule gets an exception of its own, saved
beside the rule, so `qh --all --update` keeps it too:

```bash
qh --set-access local vaultwarden     # this one on the LAN only
qh vaultwarden --update --apply       # write it into the unit
qh --set-access default vaultwarden   # back to the rule
```

The order is `--access` on the command, then the service's exception, then the
rule, then whatever is installed.

## Access

```bash
qh traccar --apply --access local     # no tsdproxy; reached on the LAN only
qh traccar --apply --access tailnet   # default
qh traccar --apply --access both
qh traccar --apply --href-local       # same as --access both (kept for old habits)
```

`--local` is shorthand for `--access local`. The `tsdproxy.*` labels are
commented out rather than deleted, so changing your mind later is an `--update`
with another mode — not a `--reinstall`, which would overwrite env, config and
secrets to change a label.

`--access tailnet` also **closes the LAN port**. The service joins the
`tsdproxy-net` network and tsdproxy reaches it at the container's own address,
so nothing of it is open on the host. Only the port tsdproxy proxies is closed:
a unit that also publishes DNS, MQTT or a torrent port keeps those in every
mode, because devices reach them directly.

An update keeps the mode the host already has, so a service installed with
`--local` does not silently rejoin the tailnet on the next version bump. Naming
`--access` on an update changes it:

```bash
qh memos --update --apply --access tailnet    # and close its LAN port
```

## Credentials

When a service has a login, the install ends with it:

```
  user:     admin
  password: 7x63tlKq...
```

Not on `--update`: it changes no credential, and `qh --all --update` would
spill every password into the terminal at once. Install and `--reinstall` do
print it, and so does a plain `qh <app>` on something already installed — which
is the deliberate way to look one up. It lands in your scrollback.

Which secret that is comes from `app.json`. Only the one that is a typed
password is printed — the JWT keys and API tokens next to it are secrets too:

```ini
`login`
user = admin
password = filebrowser-admin-password
```

A stack whose units have different logins names one per unit:

```ini
[login.windows]
user = Docker
password = windows-password

[login.chromeos]
user = admin
password = chromeos-password
```

When one secret holds both halves, in the `user:password` form the app reads,
name it once and the install splits it at the first `:`:

```ini
`login`
credentials = vaultzap-basic-auth
```

When the app has no username at all, leave `user` out and only the password is
printed — koffan's, and fmd-server's registration token:

```ini
`login`
password = koffan-password
```

`check.py` fails the build if any of those names is not a `Secret=` some unit
declares.

To type the secrets instead of generating them:

```bash
qh filebrowser --reinstall --ask-secrets --apply
```

Enter takes the generated value, so you can type the one password you log in
with and leave the rest random. Needs a terminal and `--apply`.

## Install options

An app that offers a choice at the first install (a database, say: `options` in its `app.json`, see
[manifest](./manifest.md)) asks for it in a terminal, and takes the default when there is none:

```bash
qh paperless-ngx --option database=postgres --apply
```

The units the chosen value names are installed with the app, and its environment, secrets and ordering go in a
drop-in of the main unit (`<unit>.container.d/20-options.conf`). The choice is saved in
`~/.config/quadlet-homelab/options.json` and is read-only afterwards, because changing it moves the data: remove
the app with its data and install again. An update keeps it.

### Secrets that are only wrong at the far end

An auth key the other side refuses is the worst kind of wrong value: the
install stores it, the container comes up healthy, and nothing works — the
tsdproxy case, where a refused key leaves it publishing no node at all while
its own healthcheck stays green. A `validate` entry checks the value before
storing it:

```ini
`validate`
authkey = shell podman run --rm -i ... tailscale up --authkey="$(cat)" ...
```

The value arrives on **stdin**, never on the command line, which `/proc` shows
to anyone on the machine. The contract on the exit code is what keeps the check
honest:

| exit | meaning |
| --- | --- |
| `0` | the value is good, store it |
| `1` | the value is **wrong** — say so and ask again |
| anything else | the check could not run: keep the value, print why |

That last row matters more than it looks. Without it a failed image pull, a
DNS hiccup or a rate limit would each reject a perfectly good password, in a
loop. `podman` already answers `125` when it cannot run a container at all, so
the split falls out of what the tools do anyway.

Only a `manual` secret is validated — a generated one has nothing to check —
and `--prefix` skips the whole thing, because rehearsing an install is not the
moment to reach the network. `check.py` fails the build if a `validate` key
is not a declared `Secret=`, does not start with `shell `, or has no `manual`
recipe next to it.

### Paths the install cannot guess

A `Volume=` can name a variable of the systemd --user manager instead of a path
— `${MEDIA_DATA_DIR}` in jellyfin, sonarr and the other media apps (and komga), `${FRIGATE_MEDIA_DIR}` in
frigate — because where the media lives is yours to decide. Unset, systemd
substitutes an empty string: `${MEDIA_DATA_DIR}/downloads` becomes `/downloads`
and the container does not start.

So the install checks first. With `--apply` in a terminal it asks, offering the
default from `vars` in the folder's `app.json`, and writes the answer to
`~/.config/environment.d/<app>.conf`; then it creates the folders under it.
Without a terminal it stops before writing anything and prints the line to add.

```ini
`vars`
MEDIA_DATA_DIR = ~/data
```

`check.py` fails the build if a `Volume=` uses a variable with no default here.

**Changing it later, for every app at once.** The answer is one value for the whole `systemd --user`, so the folder of all the apps that use it moves together:
`qh --set-var MEDIA_DATA_DIR=/new/path` (dry-run; `--apply` to do it, `--copy-data` to copy the old folder's content into the new one as the user the containers run as) or
**Settings → Network → Shared folders** in the panel. It writes the value once in `~/.config/environment.d/qh-vars.conf`, takes the line out of the per-app files, makes the folder with the old one's owner,
reloads systemd and restarts the apps that use it. Apps installed afterwards find the value and do not ask again. Paths inside the containers (`/data/...`) do not change.

## Questions during the install

Some `.env` values are a choice from a known list and only apply on the first
start — the Windows edition is downloaded once and never revisited. Those are
asked, with the default first:

```
VERSION — which Windows to install
  1) 11   Windows 11 Pro — 7.9 GB   [default]
  2) 10   Windows 10 Pro — 5.8 GB
```

Enter takes the default. Without a terminal the defaults are kept and the
install says so.

## Trying a service

```bash
qh memos --trial 6h --apply        # removes itself after 6 hours (1h–30d: 90m, 2d...)
qh memos --trial reboot --apply    # ...or at the next reboot of the server
qh memos --trial 1d --trial-purge --apply   # and deletes the data too
qh --trials                        # what is armed, and when each ends
qh memos --trial-keep --apply      # changed your mind: it stays
```

A systemd user timer does the removal (absolute time with `Persistent=true`, so
a machine that was off at the hour still ends it when it comes back; "reboot" is
a service wanted by `default.target` that ignores the boot it was armed in). What
runs is `qh <app> --trial-expire`, which obeys the record and nothing more, and
refuses to act before its time. The data stays unless `--trial-purge` was given
when it was armed — and that is refused if data from before already exists.
A trial is only for a fresh install of a whole service; one that is already there
is never armed. Dependencies pulled in along (tsdproxy) stay. The store offers it
as "Try it" in the install form, shows when it ends, and has a Keep button.

## Sandbox

```bash
qh traccar --apply --prefix /tmp/test
```

Redirects every path, and does not touch systemd or podman — the steps that
would are printed instead of run.

## Lifecycle

```bash
qh <app> --apply                      # install
qh <app> --update --apply             # after a version bump in the repository
qh <app> --backup --apply --out ~/backups
qh <app> --remove --apply             # stop and remove, keep the data
qh <app> --remove --purge --apply     # delete everything
```

Checking afterwards:

```bash
systemctl --user is-active <app>
podman ps --filter "name=<app>"       # confirms healthy, not just started
journalctl --user -u <app> -f
```

A service with dependencies (immich, owntracks, paperless-ngx) comes up from
the main unit alone — `Requires=` pulls the chain. To stop it for a backup,
stop them all together, or the dependencies keep writing.

Removing the unit does not deregister the tailnet node by itself: tsdproxy never deletes the node it made. Two ways to take it off:

- **In the Tailscale admin**, by hand (what you do with no token).
- **With an API token, automatically.** Make an access token in the admin (Settings, Keys, *Generate access token*; 90 days at most) and give it
  to qh once: Settings, Network, *Clean up tailnet nodes* in the panel, or `qh --tailnet-key` (it reads the token hidden, checks it against the
  API and keeps it as the Podman secret `tailscale-api-key`). From then on `qh <app> --remove` waits for tsdproxy to let go of the node and
  deletes it (only an **offline** node, and only one that carries the tsdproxy tag). `qh --tailnet-health` (the Tailnet card in Metrics) shows this machine on the tailnet and the certificate of each app. When an app has no certificate because of Let's Encrypt limit (50 new certificates a week per tailnet), the install check and the card say so, with the time to retry.
  `qh --tailnet-prune` lists, and with `--apply` deletes,
  the nodes of apps that are **not installed any more**: tagged, offline for 14 days or more (`--tailnet-days N`). It never touches an
  installed app's node, an online one, or a device with no tag (your phone, your laptop).

  The tag is the guard: make the tsdproxy auth key with the tag `tag:tsdproxy` (Settings, Keys, *Tags*) and declare it under `tagOwners` in the
  access policy; a node made by a key without it is never deleted by the cleanup. `api_tag` and `prune_days` in
  `~/.config/quadlet-homelab/network.json` change the tag and the days. The token can read and delete every device of the account, so it is
  as sensitive as the tsdproxy key: the panel sends it through stdin and never shows it back. Only on the Tailscale network; on Headscale
  `headscale nodes delete` does the same.

## The network

`qh --network` is how the tailnet is chosen and switched (local only, Tailscale or Headscale): see
[the README](../README.md#the-network-tailscale-headscale-or-local-only). It is a plan like every other (dry-run
unless `--apply`), and the panel's Settings → Network runs the same command.

### Names on a tailnet are public

With Tailscale, HTTPS certificates put each node's full name (`<node>.<your-tailnet>.ts.net`) in the public
[Certificate Transparency](https://tailscale.com/kb/1153/enabling-https) logs. Anyone can search them, and an entry
cannot be removed. The apps stay reachable only from your tailnet, but their names can be read. A node is named after
the app, and an [instance](#instances) after `<app>-<name>`, so do not put a person's name, a customer, an address or
anything else private in an instance name (or in the computer's name). The Headscale and local-only choices issue no
public certificate.

### Who is calling: identity headers

tsdproxy (2.3.4) tells each app which tailnet user made the request, with `X-Forwarded-User`, `X-Forwarded-Email`,
`X-Forwarded-Preferred-Username`, `X-Auth-Request-User`, `X-Auth-Request-Email`, `Remote-User` and `X-Tsdproxy-*`.
`…-Email` carries the login name, and a tagged device has no user, so they arrive empty. A value the client sends in
any of those is replaced. It does **not** send Tailscale Serve's `Tailscale-User-*`, nor `X-Auth-Email`/`X-Auth-Sig`,
and it lets whatever the client wrote in them, or in `X-Forwarded-Groups`, reach the app: do not configure an app to
trust those (measured 2026-12-24). The same goes for the headers above on an app that also opens a port on the LAN, where nothing replaces
them. No app here is configured to sign people in by header. `tsdproxy.identity_headers=false` turns them off for one
app (from its source, not tried here).

### Tailscale SSH on the host (optional)

To reach a shell on the server over the tailnet, with no port open on the network and no SSH keys to hand out, turn on
[Tailscale SSH](https://tailscale.com/kb/1193/tailscale-ssh) on the host (not in a container):

```bash
sudo tailscale set --ssh
```

Run it from the machine itself or from a LAN session: it hangs the SSH sessions already open to the machine's tailnet
address. Who may connect is set by the `ssh` rules of the tailnet's access policy. The default one lets you into your
own devices, asking you to sign in again every 12 hours (check mode), and does **not** cover a tagged device: a tagged
server needs a rule of its own. It answers port 22 only for traffic coming from the tailnet; `sshd` and its
configuration are left as they are.

## Updates roll back by themselves

`qh <app> --update --apply` (and the panel's update button) keeps the units and the version pin it is about to
replace. After the restart it waits up to 120 seconds for every restarted container to be healthy (a unit
with no healthcheck must stay active for a few seconds); if one does not start, is unhealthy, or restarts in a
loop, the previous units and pin are put back, the services restart on the old version, and the run ends as a
failure with a `[rolled back]` line, which the history shows as "rolled back to the previous version". The new
image stays pulled. `--rollback-wait SECONDS` changes the wait, and `0` turns the rollback off. An install, a
restore and a unit that was stopped on purpose are not part of it.

The rollback puts the units and the version back, not the data: a new version that migrates the database and then fails leaves
a database the old one cannot read. An update takes the cold backup of the data first, **by default on a real host**
(`--backup-first [DIR]` picks the folder, default `~/.local/share/qh-backups`, where only the two newest of each app are kept; `--no-backup-first` skips it; with `--prefix`, a
sandbox, it is off unless asked). It is skipped with a warning above 1 GB (take one by hand with `--backup`). A database's folder is
owned by the container's user and this user cannot list it, so its size is read with `podman unshare du`; if even that fails the
backup is still taken and the warning says the size was not measured. The panel passes the flag on every update too. Old archives are not removed. A backup holds the data and the app's secrets and env file, so the archive is written 0600, in a folder made 0700.

## Instances

The same app can be installed more than once: **New instance** in the app's panel, or

```bash
qh memos --instance casa --apply        # installs memos-casa
```

An instance is its own app, `<app>-<name>`: its units, containers, network, volumes, `.env`, secrets and
tsdproxy name carry the suffix, and a published host port moves to the next free one (kept in the record).
What is shared stays shared (`tsdproxy-net`, the image, other apps' folders). From then on you name it like any
app: `qh memos-casa --update`, `--backup`, `--remove`, and the panel lists it as a card of its own, with
backup, update, customize and remove.

How it works: `qh` writes a derived copy of the app's folder beside it, `apps/<app>-<name>/` (git ignores it,
`check.py` skips it), and rebuilds it from the base app on every run, so a change to the app reaches its
instances. The record is `~/.config/quadlet-homelab/instances.json`. An app that uses the host network or a range
of ports cannot be instanced, and an app with several containers is best left to one instance unless you need
both: container-internal names are not rewritten. Install options (`--option`) work per instance.

## From a Docker Compose file

In the panel: **Settings → Install from a Docker Compose file**. Paste the file, give the app a name, look at the
preview, install. In the terminal (advanced):

```bash
qh --import compose.yml --name myapp           # preview: what would be written, and what could not be carried over
qh --import compose.yml --name myapp --apply   # installs; `-` reads the file from stdin
```

The result is an ordinary app, `apps/<name>/` (git ignores it, `check.py` skips it, like an instance), with its own
`app.json`, so update, backup and removal work as for any other. What the conversion does: the image gets a pinned tag
and digest (a missing tag or `latest` is resolved in the registry); ports become `PublishPort=` on the next free host
port; named volumes become folders under `~/.config/containers/volumes/<name>/` with `:Z`; `environment` goes to a
`.env`, and password-like names become Podman secrets with a new random value; several services get their own
network and `<name>-<service>` units; `healthcheck` becomes the unit's health block. Every unit gets
`NoNewPrivileges` and a `PidsLimit`; deeper hardening is up to you, by testing.

Refused, with the reason: `build`, `extends`, `profiles`, `privileged`, `pid`/`ipc` of the host, the Docker socket,
top-level `secrets`/`configs`, volumes under `/etc`, `/proc`, `/usr`… Anchors and aliases of YAML are not read.
The record is kept in `instances.json` (the folder is rebuilt from it on every run).

From an image, with no compose file: the same panel block has **…or start from an image** (search Docker Hub, then image,
ports, volumes, variables, restart and limits; it writes the compose into the box and the rest is the same), and in the
terminal `qh --import-image nginx:1.27 --name myapp --port 8080:80 --volume data:/data --env KEY=value --mem-limit 512m --cpu-limit 1 --apply`.

**Hardening probe.** `qh <name> --harden --apply` (panel: **Test hardening**) tries, unit by unit, `DropCapability=ALL` and
`ReadOnly=true` + `Tmpfs=/tmp`, restarts the unit and waits for it to be healthy; what stays healthy is kept in the unit
(and in the app's record), what fails is recorded with the error in `hardening.json` in the app folder. Run it on an
installed app: it restarts its containers. It does not try `User=` (it needs a `podman unshare chown` of each volume) and
does not add capabilities back (a container that binds a port below 1024 is refused for `DropCapability=ALL`; add
`AddCapability=NET_BIND_SERVICE` by hand, as in the conventions).
