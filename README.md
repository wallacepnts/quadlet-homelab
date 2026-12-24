# Quadlet Homelab

**[🇧🇷 Leia em português](./docs/pt-BR/README.md)**

372 self-hosted services as [Podman Quadlet](https://docs.podman.io/en/latest/markdown/podman-systemd.unit.5.html)
units, rootless, one service per folder.

## Quick start

```bash
curl -fsSL https://raw.githubusercontent.com/wallacepnts/quadlet-homelab/main/bootstrap.sh | bash
```

Debian and Ubuntu ship neither `curl` nor `wget` in a bare install — measured
on their base images. There you are installing packages anyway, so install
`git`, which the bootstrap needs regardless:

```bash
git clone https://github.com/wallacepnts/quadlet-homelab
bash quadlet-homelab/bootstrap.sh
```

It checks git/python3/podman and `systemd --user`, creates Podman's folders,
clones the repository into `~/quadlet-homelab`, links the tools into `~/.local/bin`, and
**starts the web panel** as a `systemd --user` service of yours. No `sudo`, no packages
installed. It asks once where you will open the panel from (this machine only, the local
network, or the tailnet) and ends by printing the address, where you make your account on the first visit:

```
  panel is up: http://127.0.0.1:8484
  first access: open the address and make your account (user and password) now
```

**Open that address in a browser: that is how you use this.** The panel has a Store (all
83 services, by category, with screenshots) and My apps (what is installed, as a launcher).
From it you install an app (it asks only what that app needs, and lets you customize ports,
volumes and variables first, or try it for a few hours), update it with one button, back it up,
restore it, change its settings, read its logs live, open a console in its container, pause,
stop or remove it, and see the host's load, memory and temperature. Every button runs the same
`qh` engine a terminal would; nothing in the panel is a second implementation.

Every service is reachable at `http://<host-ip>:<port>` with nothing else set
up — no domain, no certificate, no router change.

<details>
<summary>The terminal, if you prefer it (advanced)</summary>

```bash
qh                   # the services
qh memos             # the plan for one, without installing
qh memos --apply     # do it
```

[Installing and operating](./docs/installing.md) lists every mode.
</details>

## Updating

Two different things, in this order.

**The repository** — the units and the recipes. Re-run the same command, or
pull the clone; they do the same thing:

```bash
curl -fsSL https://raw.githubusercontent.com/wallacepnts/quadlet-homelab/main/bootstrap.sh | bash
```

It fast-forwards the clone and creates the links that are missing — one already
pointing at another clone is named, not moved. A clone that has diverged is left
alone and told about, so local edits are never dropped.

**The services on the host** — nothing moves until you say so. In the panel, an app with a
newer release shows an **Update to X** button, and My apps has **Update all** for the ones that
have something to take (each restarts; a failure does not stop the rest). A newer unit in the
repository does not change the file already installed. The same from a terminal:

```bash
qh-updates                     # which images are behind their upstream release
qh memos --update --apply      # one service
qh --all --update --apply      # after a round of bumps
```

`--update` re-copies the units, pulls the image and restarts. It touches no
volume, no `.env` and no secret. A service already in sync is skipped — and
that means the running container too, not just the file: Quadlet bakes the
labels in at creation, so a unit correct on disk can still be backed by a
container running the previous ones. A moving tag (`latest`) is always
pulled. To go through anyway, use `--reinstall`.

## Why rootless

Most container managers run Docker through one daemon that runs as root, and the `docker` group is passwordless root on the host.
Here nothing runs as root: the containers live in your user's namespaces, the services are `systemd --user` units, and the panel is
a process of yours that never mounts the container socket in an app (it only reads your user's Podman socket, to list, with no write through it). The few things the host needs once (the subuid range, lingering) are
`sudo` steps you take on purpose; the installer and the panel do not.

| | Docker with a root daemon | This repository |
| --- | --- | --- |
| Privilege model | The daemon is root; the `docker` group is root | Rootless Podman, containers in user namespaces |
| If a container is escaped | The whole host: system, files, credentials | A user without privileges |
| Engine | One daemon: if it dies, every app dies | No daemon: each container is supervised by systemd |
| Service management | Its own restart policy | Native Quadlet units: dependencies, health, start order |
| Volumes | Root-owned `/var/lib/docker` | Folders of yours, with a private SELinux label (`:Z`) per service |
| Versions | `latest` is common | A pinned version or digest on every image; `check.py` refuses a floating tag |
| Inside the container | What the image brings | Measured per container: `DropCapability=ALL`, `NoNewPrivileges`, `PidsLimit`, `ReadOnly`, `User` where the app takes them (rule 20) |
| The container socket | Often mounted into apps | Never mounted into an app |

The measured state of each container, and what each image refused, is in [`docs/hardening.md`](./docs/hardening.md).

## Requirements

- **Podman 5.4.2 or newer.** The minimum of the whole repository (rule 23 of the
  conventions); 6.x is what the units are run and verified on. An app whose units use a
  newer Quadlet key says so, and `qh` checks it before installing. (628 of the 642 units use it,
  `Notify=healthy`, which is why 4.x is not supported.)
- **systemd with a user session** and cgroups v2.
- **`network-online.target` reached at boot.** Quadlet orders every unit it
  generates behind `podman-user-wait-network-online.service`, which loops on
  `until systemctl is-active network-online.target` until its 90s timeout. A
  target is only activated when something wants it, and desktops often want
  nothing — measured on Tumbleweed with KDE, where the one unit asking for it
  was a oneshot that had already finished. The dependency is `Wants=`, so the
  service does come up: ninety seconds late, on every single start.
  `sudo systemctl add-wants multi-user.target network-online.target` settles
  it, and the boot then waits for `NetworkManager-wait-online` — seconds when
  the machine has a network, `NM_ONLINE_TIMEOUT` when it does not.
- **SELinux**, if your distribution has it. The units carry `:Z` on 125 volume
  lines; where SELinux is absent those are ignored and nothing breaks, but the
  per-container isolation they ask for is not there either. The six units that
  mount Podman's socket need more than a label — `:z` alone leaves them healthy
  and blind, seeing no containers at all, so they declare
  `SecurityLabelType=container_runtime_t` (rule 16 of the conventions).
- `/dev/kvm` for the six VM services, and `/dev/net/tun` for those plus
  gluetun. Both are `0666` on a usual install, so rootless reaches them with no
  group change.
- `/dev/dri`, only for `chromeos`, which passes the host GPU through. This
  one is `0660 root:render`, and it works without joining that group only
  because logind puts an ACL on it for the **active session**. A headless host
  running on `enable-linger` with no seat may not have that ACL, and the
  symptom is a container that starts and renders in software. Check it with
  `getfacl /dev/dri/renderD128` before blaming the image.

```bash
podman --version
systemctl is-active network-online.target
```

Measured, by installing podman in each and reading the version (a rolling distribution moves: MicroOS follows Tumbleweed, so it reaches 6 when its snapshot does):

| Distribution | Podman | |
| --- | --- | --- |
| Arch | 6.0.2 | works |
| openSUSE Tumbleweed | 6.1.4 | works |
| openSUSE Slowroll | 6.0.2 | works |
| openSUSE MicroOS, Aeon, Kalpa | 5.8 | accepted, not verified |
| Fedora 42 | 5.8.2 | accepted, not verified |
| Debian 13 | 5.4.2 | accepted, not verified |
| openSUSE Leap 16.0 | 5.4.2 | accepted, not verified |
| Ubuntu 25.04 | 5.4.1 | **too old** (below 5.4.2) |
| Ubuntu 24.04 LTS | 4.9.3 | **too old** |
| openSUSE Leap 15.6 | 4.9.5 | **too old** |
| Debian 12 | 4.3.1 | **too old** |

Aeon and Kalpa are MicroOS with a desktop and share its repositories. Leap
Micro follows the Leap generation it was built from, so its 5.x line inherits
Leap 15's problem — it publishes no container image and was not measured here.

## Services

<!-- services:begin (generated from apps/*/app.json: python3 check.py --readme) -->

[Media](#media) · [Files & documents](#files--documents) · [Notes & knowledge](#notes--knowledge) · [Communication](#communication) · [Work & business](#work--business) · [Home & life](#home--life) · [Web & publishing](#web--publishing) · [Dev & infrastructure](#dev--infrastructure)

### Media

#### Media Streaming (14)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/mstream/icon.svg" width="48" height="48" alt=""> | [mStream](./apps/mstream) | Streams your music collection. |

##### Music & Audio Streaming (6)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/airsonic-advanced/icon.svg" width="48" height="48" alt=""> | [Airsonic-Advanced](./apps/airsonic-advanced) | A music server compatible with Subsonic apps. |
| <img src="./apps/audiobookshelf/icon.svg" width="48" height="48" alt=""> | [Audiobookshelf](./apps/audiobookshelf) | A server for your audiobooks and podcasts. |
| <img src="./apps/audiosilo/icon.svg" width="48" height="48" alt=""> | [AudioSilo](./apps/audiosilo) | Your audiobooks, streamed to any device. |
| <img src="./apps/karaoke-eternal/icon.png" width="48" height="48" alt=""> | [Karaoke Eternal](./apps/karaoke-eternal) | Run karaoke parties from your own songs. |
| <img src="./apps/navidrome/icon.svg" width="48" height="48" alt=""> | [Navidrome](./apps/navidrome) | Your music, streamed to any Subsonic app. |
| <img src="./apps/pikaraoke/icon.png" width="48" height="48" alt=""> | [PiKaraoke](./apps/pikaraoke) | A karaoke system that plays YouTube and your songs. |

##### Media Servers (4)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/emby/icon.svg" width="48" height="48" alt=""> | [Emby Server](./apps/emby) | A media server for your own library. |
| <img src="./apps/jellyfin/icon.svg" width="48" height="48" alt=""> | [Jellyfin](./apps/jellyfin) | A media server for your home collection. |
| <img src="./apps/plex/icon.svg" width="48" height="48" alt=""> | [Plex Media Server](./apps/plex) | Stream your media to any device. |
| <img src="./apps/stash/icon.svg" width="48" height="48" alt=""> | [Stash](./apps/stash) | Organizes and plays your video collection. |

##### Video Streaming (3)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/dispatcharr/icon.svg" width="48" height="48" alt=""> | [Dispatcharr](./apps/dispatcharr) | Manage and proxy your IPTV streams. |
| <img src="./apps/nuvio/icon.png" width="48" height="48" alt=""> | [Nuvio](./apps/nuvio) | The backend of the Nuvio apps: accounts, library and sync. |
| <img src="./apps/tvheadend/icon.svg" width="48" height="48" alt=""> | [Tvheadend](./apps/tvheadend) | A TV streaming and recording server. |

#### Games (8)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/deck-lotus/icon.png" width="48" height="48" alt=""> | [Deck Lotus](./apps/deck-lotus) | Build, test and price your Magic: The Gathering decks. |
| <img src="./apps/grimorio/icon.svg" width="48" height="48" alt=""> | [Grimório](./apps/grimorio) | Build, test and play your Magic: The Gathering decks. |
| <img src="./apps/manavault/icon.svg" width="48" height="48" alt=""> | [ManaVault](./apps/manavault) | Your Magic collection and decks, self-hosted. |
| <img src="./apps/phase-rs/icon.png" width="48" height="48" alt=""> | [phase.rs](./apps/phase-rs) | Play Magic: The Gathering in the browser, with friends. |

##### Game Server Panels (4)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/pkvault/icon.svg" width="48" height="48" alt=""> | [PKVault](./apps/pkvault) | Manage your Pokémon save files. |
| <img src="./apps/retrom/icon.svg" width="48" height="48" alt=""> | [Retrom](./apps/retrom) | A library for your retro games. |
| <img src="./apps/romarr/icon.svg" width="48" height="48" alt=""> | [ROMarr](./apps/romarr) | The *arr for games: finds and files ROMs. |
| <img src="./apps/romm/icon.svg" width="48" height="48" alt=""> | [RomM](./apps/romm) | Your game ROM library, with a browser player. |

#### Media Management (52)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/autobrr/icon.svg" width="48" height="48" alt=""> | [autobrr](./apps/autobrr) | Grabs new torrent releases the moment they are announced. |
| <img src="./apps/bazarr/icon.svg" width="48" height="48" alt=""> | [Bazarr](./apps/bazarr) | Subtitles for your movies and series. |
| <img src="./apps/beets/icon.svg" width="48" height="48" alt=""> | [beets](./apps/beets) | Organizes and tags your music library. |
| <img src="./apps/bitmagnet/icon.svg" width="48" height="48" alt=""> | [bitmagnet](./apps/bitmagnet) | Builds a searchable torrent index from the DHT. |
| <img src="./apps/blender/icon.svg" width="48" height="48" alt=""> | [Blender](./apps/blender) | Blender, in your browser. |
| <img src="./apps/calibre/icon.svg" width="48" height="48" alt=""> | [Calibre](./apps/calibre) | The Calibre e-book manager, in your browser. |
| <img src="./apps/chaptarr/icon.svg" width="48" height="48" alt=""> | [Chaptarr](./apps/chaptarr) | Audiobooks and ebooks, the *arr way. |
| <img src="./apps/cleanuparr/icon.svg" width="48" height="48" alt=""> | [Cleanuparr](./apps/cleanuparr) | Removes stalled and malicious downloads from the arr apps. |
| <img src="./apps/configarr/icon.svg" width="48" height="48" alt=""> | [Configarr](./apps/configarr) | TRaSH Guides profiles for the arr apps, from a YAML file. |
| <img src="./apps/dashbrr/icon.svg" width="48" height="48" alt=""> | [Dashbrr](./apps/dashbrr) | One dashboard for your *arr apps and media servers. |
| <img src="./apps/deluge/icon.svg" width="48" height="48" alt=""> | [Deluge](./apps/deluge) | A torrent client with a web interface. |
| <img src="./apps/doory/icon.png" width="48" height="48" alt=""> | [Doory](./apps/doory) | An open source design editor, an alternative to Canva. |
| <img src="./apps/downtify/icon.svg" width="48" height="48" alt=""> | [Downtify](./apps/downtify) | Download Spotify songs and playlists. |
| <img src="./apps/draftila/icon.svg" width="48" height="48" alt=""> | [Draftila](./apps/draftila) | A collaborative interface design tool. |
| <img src="./apps/flaresolverr/icon.svg" width="48" height="48" alt=""> | [FlareSolverr](./apps/flaresolverr) | Gets Prowlarr past the Cloudflare checks of some indexers. |
| <img src="./apps/gimp/icon.svg" width="48" height="48" alt=""> | [GIMP](./apps/gimp) | GIMP, in your browser. |
| <img src="./apps/handbrake/icon.png" width="48" height="48" alt=""> | [HandBrake](./apps/handbrake) | HandBrake, in your browser. |
| <img src="./apps/holyarrs/icon.svg" width="48" height="48" alt=""> | [HolyArrs](./apps/holyarrs) | Shows, movies and music in one app. |
| <img src="./apps/inkscape/icon.svg" width="48" height="48" alt=""> | [Inkscape](./apps/inkscape) | Inkscape, in your browser. |
| <img src="./apps/jackett/icon.svg" width="48" height="48" alt=""> | [Jackett](./apps/jackett) | One API for many torrent trackers. |
| <img src="./apps/jellydash/icon.svg" width="48" height="48" alt=""> | [Jellydash](./apps/jellydash) | A dashboard for Jellyfin: sessions, history and stats. |
| <img src="./apps/jellyglance/icon.svg" width="48" height="48" alt=""> | [JellyGlance](./apps/jellyglance) | A dashboard for your Jellyfin server. |
| <img src="./apps/kometa/icon.svg" width="48" height="48" alt=""> | [Kometa](./apps/kometa) | Collections, overlays and metadata for Plex. |
| <img src="./apps/krita/icon.png" width="48" height="48" alt=""> | [Krita](./apps/krita) | Krita, in your browser. |
| <img src="./apps/lazylibrarian/icon.png" width="48" height="48" alt=""> | [LazyLibrarian](./apps/lazylibrarian) | Follows authors and downloads their books. |
| <img src="./apps/lidarr/icon.svg" width="48" height="48" alt=""> | [Lidarr](./apps/lidarr) | Music collection manager. |
| <img src="./apps/medusa/icon.svg" width="48" height="48" alt=""> | [Medusa](./apps/medusa) | Keeps your TV shows up to date. |
| <img src="./apps/metube/icon.svg" width="48" height="48" alt=""> | [MeTube](./apps/metube) | Download videos from the web. |
| <img src="./apps/mylar3/icon.png" width="48" height="48" alt=""> | [Mylar3](./apps/mylar3) | Downloads and organizes comic books. |
| <img src="./apps/nzbget/icon.svg" width="48" height="48" alt=""> | [NZBGet](./apps/nzbget) | A light Usenet downloader. |
| <img src="./apps/nzbhydra2/icon.svg" width="48" height="48" alt=""> | [NZBHydra 2](./apps/nzbhydra2) | One search across your Usenet indexers. |
| <img src="./apps/ombi/icon.svg" width="48" height="48" alt=""> | [Ombi](./apps/ombi) | Lets your users request movies and shows. |
| <img src="./apps/orcah-studio/icon.svg" width="48" height="48" alt=""> | [Orcah Studio](./apps/orcah-studio) | Search your videos and scenes in plain language. |
| <img src="./apps/penpot/icon.svg" width="48" height="48" alt=""> | [Penpot](./apps/penpot) | The open source design and prototyping tool. |
| <img src="./apps/pinchflat/icon.png" width="48" height="48" alt=""> | [Pinchflat](./apps/pinchflat) | Mirror YouTube channels and playlists to your media library. |
| <img src="./apps/prowlarr/icon.svg" width="48" height="48" alt=""> | [Prowlarr](./apps/prowlarr) | Indexer manager for Sonarr, Radarr and Lidarr. |
| <img src="./apps/qbittorrent/icon.svg" width="48" height="48" alt=""> | [qBittorrent](./apps/qbittorrent) | A torrent client with a web interface. |
| <img src="./apps/radarr/icon.svg" width="48" height="48" alt=""> | [Radarr](./apps/radarr) | Movie collection manager. |
| <img src="./apps/recyclarr/icon.svg" width="48" height="48" alt=""> | [Recyclarr](./apps/recyclarr) | TRaSH Guides profiles for Sonarr and Radarr. |
| <img src="./apps/rembg/icon.svg" width="48" height="48" alt=""> | [rembg](./apps/rembg) | Remove the background from images. |
| <img src="./apps/ryot/icon.png" width="48" height="48" alt=""> | [Ryot](./apps/ryot) | Track your media, games, books and workouts. |
| <img src="./apps/sabnzbd/icon.svg" width="48" height="48" alt=""> | [SABnzbd](./apps/sabnzbd) | A Usenet downloader. |
| <img src="./apps/scrob/icon.svg" width="48" height="48" alt=""> | [Scrob](./apps/scrob) | Track the movies and shows you watch. |
| <img src="./apps/seerr/icon.svg" width="48" height="48" alt=""> | [Seerr](./apps/seerr) | Request movies and series for your media server. |
| <img src="./apps/sickgear/icon.png" width="48" height="48" alt=""> | [SickGear](./apps/sickgear) | A TV show manager and fetcher. |
| <img src="./apps/sonarr/icon.svg" width="48" height="48" alt=""> | [Sonarr](./apps/sonarr) | TV series collection manager. |
| <img src="./apps/tautulli/icon.svg" width="48" height="48" alt=""> | [Tautulli](./apps/tautulli) | Statistics and monitoring for a Plex server. |
| <img src="./apps/tdarr/icon.svg" width="48" height="48" alt=""> | [Tdarr](./apps/tdarr) | Transcodes and checks your media library automatically. |
| <img src="./apps/transmission/icon.svg" width="48" height="48" alt=""> | [Transmission](./apps/transmission) | A light torrent client with a web interface. |
| <img src="./apps/unpackerr/icon.svg" width="48" height="48" alt=""> | [Unpackerr](./apps/unpackerr) | Extracts compressed downloads for the arr apps. |
| <img src="./apps/wizarr/icon.svg" width="48" height="48" alt=""> | [Wizarr](./apps/wizarr) | Invite people to your Jellyfin and walk them through it. |
| <img src="./apps/your-spotify/icon.svg" width="48" height="48" alt=""> | [Your Spotify](./apps/your-spotify) | Your own Spotify listening statistics. |

#### Photo Galleries (6)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/foldergram/icon.svg" width="48" height="48" alt=""> | [Foldergram](./apps/foldergram) | A photo and video gallery for your folders. |
| <img src="./apps/immich/icon.svg" width="48" height="48" alt=""> | [Immich](./apps/immich) | Back up and browse your photos and videos. |
| <img src="./apps/lychee/icon.svg" width="48" height="48" alt=""> | [Lychee](./apps/lychee) | A photo gallery for your own server. |
| <img src="./apps/photoprism/icon.svg" width="48" height="48" alt=""> | [PhotoPrism](./apps/photoprism) | Your photo library, sorted by itself. |
| <img src="./apps/piwigo/icon.svg" width="48" height="48" alt=""> | [Piwigo](./apps/piwigo) | A photo gallery for your albums, shared or private. |
| <img src="./apps/pixelfed/icon.svg" width="48" height="48" alt=""> | [Pixelfed](./apps/pixelfed) | Photo sharing, a self-hosted Instagram. |

### Files & documents

#### File Transfer (24)

##### File Sync & Sharing (12)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/duplicati/icon.svg" width="48" height="48" alt=""> | [Duplicati](./apps/duplicati) | Encrypted backups to the cloud or a disk. |
| <img src="./apps/filerun/icon.svg" width="48" height="48" alt=""> | [FileRun](./apps/filerun) | Your own file drive, with a paid license. |
| <img src="./apps/nextcloud/icon.svg" width="48" height="48" alt=""> | [Nextcloud](./apps/nextcloud) | Your own cloud: files, calendar, contacts and more. |
| <img src="./apps/owncloud/icon.svg" width="48" height="48" alt=""> | [ownCloud](./apps/owncloud) | Your own cloud for files. |
| <img src="./apps/oxicloud/icon.svg" width="48" height="48" alt=""> | [OxiCloud](./apps/oxicloud) | A light private cloud for files, calendars and contacts. |
| <img src="./apps/phylum/icon.svg" width="48" height="48" alt=""> | [Phylum](./apps/phylum) | Cloud file storage with offline-first clients. |
| <img src="./apps/pydio-cells/icon.png" width="48" height="48" alt=""> | [Pydio Cells](./apps/pydio-cells) | Share and sync files with your team and clients. |
| <img src="./apps/rsnapshot/icon.svg" width="48" height="48" alt=""> | [rsnapshot](./apps/rsnapshot) | Scheduled snapshots of a folder. |
| <img src="./apps/seafile/icon.svg" width="48" height="48" alt=""> | [Seafile](./apps/seafile) | File sync and sharing with libraries and a web app. |
| <img src="./apps/staaash/icon.svg" width="48" height="48" alt=""> | [Staaash](./apps/staaash) | A drive for your homelab: files, sync and share links. |
| <img src="./apps/syncthing/icon.svg" width="48" height="48" alt=""> | [Syncthing](./apps/syncthing) | Sync files between your devices. |
| <img src="./apps/zerobyte/icon.svg" width="48" height="48" alt=""> | [Zerobyte](./apps/zerobyte) | Backs up your apps' data. |

##### Object Storage & File Servers (1)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/rclone/icon.svg" width="48" height="48" alt=""> | [rclone](./apps/rclone) | Move files between your cloud accounts. |

##### Peer-to-Peer File Sharing (3)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/pairdrop/icon.svg" width="48" height="48" alt=""> | [PairDrop](./apps/pairdrop) | Send files between your devices from the browser. |
| <img src="./apps/pyload-ng/icon.svg" width="48" height="48" alt=""> | [pyLoad-ng](./apps/pyload-ng) | A download manager for file hosters. |
| <img src="./apps/resilio-sync/icon.svg" width="48" height="48" alt=""> | [Resilio Sync](./apps/resilio-sync) | Sync folders between devices, no cloud. |

##### File Upload & Drop (5)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/chibisafe/icon.svg" width="48" height="48" alt=""> | [chibisafe](./apps/chibisafe) | Upload files and share them by link. |
| <img src="./apps/pingvin-share-x/icon.svg" width="48" height="48" alt=""> | [Pingvin Share X](./apps/pingvin-share-x) | Your own file sharing service, WeTransfer style. |
| <img src="./apps/projectsend/icon.svg" width="48" height="48" alt=""> | [ProjectSend](./apps/projectsend) | Share files with clients through a private area. |
| <img src="./apps/sharry/icon.svg" width="48" height="48" alt=""> | [Sharry](./apps/sharry) | Send files with links that expire. |
| <img src="./apps/xbackbone/icon.svg" width="48" height="48" alt=""> | [XBackBone](./apps/xbackbone) | Receives screenshots and files, shares links. |

##### Web File Managers (3)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/copyparty/icon.svg" width="48" height="48" alt=""> | [CopyParty](./apps/copyparty) | A file server you can upload to from any device. |
| <img src="./apps/filebrowser/icon.svg" width="48" height="48" alt=""> | [FileBrowser Quantum](./apps/filebrowser) | A file manager in your browser. |
| <img src="./apps/folderhost/icon.svg" width="48" height="48" alt=""> | [FolderHost](./apps/folderhost) | A web file manager with users and permissions. |

#### Document Management (18)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/bentopdf/icon.svg" width="48" height="48" alt=""> | [BentoPDF](./apps/bentopdf) | A PDF toolkit that runs in your browser. |
| <img src="./apps/documenso/icon.svg" width="48" height="48" alt=""> | [Documenso](./apps/documenso) | Sign documents online. |
| <img src="./apps/docuseal/icon.svg" width="48" height="48" alt=""> | [DocuSeal](./apps/docuseal) | Sign documents on your own server. |
| <img src="./apps/dossier/icon.svg" width="48" height="48" alt=""> | [Dossier](./apps/dossier) | Tailor resumes with AI and track your job applications. |
| <img src="./apps/mdrop/icon.svg" width="48" height="48" alt=""> | [mdrop](./apps/mdrop) | Turn documents into Markdown. |
| <img src="./apps/docspace/icon.png" width="48" height="48" alt=""> | [ONLYOFFICE DocSpace](./apps/docspace) | Rooms to store, share and co-edit files. |
| <img src="./apps/paperless-ngx/icon.svg" width="48" height="48" alt=""> | [Paperless-ngx](./apps/paperless-ngx) | Scan and search your paper documents. |
| <img src="./apps/papra/icon.svg" width="48" height="48" alt=""> | [Papra](./apps/papra) | A minimalist archive for your documents. |
| <img src="./apps/savapage/icon.png" width="48" height="48" alt=""> | [SavaPage](./apps/savapage) | A print portal: web print queue, quotas and accounting. |
| <img src="./apps/snapotter/icon.png" width="48" height="48" alt=""> | [SnapOtter](./apps/snapotter) | Convert and edit PDFs, images, video and audio. |
| <img src="./apps/stirling-pdf/icon.svg" width="48" height="48" alt=""> | [Stirling-PDF](./apps/stirling-pdf) | Edit and convert PDF files. |

##### E-books (7)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/bookorbit/icon.svg" width="48" height="48" alt=""> | [BookOrbit](./apps/bookorbit) | A reading space for ebooks and audiobooks. |
| <img src="./apps/calibre-web/icon.svg" width="48" height="48" alt=""> | [Calibre-Web](./apps/calibre-web) | Read your Calibre library in the browser. |
| <img src="./apps/calibre-web-automated/icon.svg" width="48" height="48" alt=""> | [Calibre-Web-Automated](./apps/calibre-web-automated) | Read and manage your ebook library in the browser. |
| <img src="./apps/cops/icon.png" width="48" height="48" alt=""> | [COPS](./apps/cops) | A light web catalog for a Calibre library. |
| <img src="./apps/kavita/icon.svg" width="48" height="48" alt=""> | [Kavita](./apps/kavita) | A fast reader for comics, manga and books. |
| <img src="./apps/komga/icon.svg" width="48" height="48" alt=""> | [Komga](./apps/komga) | Read your comics and manga. |
| <img src="./apps/ubooquity/icon.png" width="48" height="48" alt=""> | [Ubooquity](./apps/ubooquity) | A home server for comics and e-books. |

#### Archiving & Digital Preservation (2)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/archivebox/icon.svg" width="48" height="48" alt=""> | [ArchiveBox](./apps/archivebox) | Save web pages for good, in formats that last. |
| <img src="./apps/kiwix/icon.svg" width="48" height="48" alt=""> | [Kiwix](./apps/kiwix) | Read Wikipedia and other libraries offline. |

#### Office Suites (4)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/collabora/icon.svg" width="48" height="48" alt=""> | [Collabora](./apps/collabora) | Edit documents in your browser. |
| <img src="./apps/edentext/icon.svg" width="48" height="48" alt=""> | [EdenText](./apps/edentext) | A word processor in the browser, for docx and odt. |
| <img src="./apps/libreoffice/icon.svg" width="48" height="48" alt=""> | [LibreOffice](./apps/libreoffice) | The LibreOffice suite, in your browser. |
| <img src="./apps/onlyoffice/icon.svg" width="48" height="48" alt=""> | [ONLYOFFICE Docs](./apps/onlyoffice) | Document editors for Nextcloud and others. |

### Notes & knowledge

#### Feed Readers (3)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/freshrss/icon.svg" width="48" height="48" alt=""> | [FreshRSS](./apps/freshrss) | Read all your news feeds in one place. |
| <img src="./apps/rsshub/icon.svg" width="48" height="48" alt=""> | [RSSHub](./apps/rsshub) | RSS feeds for sites that do not have one. |
| <img src="./apps/rsspub/icon.svg" width="48" height="48" alt=""> | [rsspub](./apps/rsspub) | Your feeds as a daily newspaper for your e-reader. |

#### Note-taking & Editors (17)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/affine/icon.svg" width="48" height="48" alt=""> | [AFFiNE](./apps/affine) | Docs, whiteboards and databases in one workspace. |
| <img src="./apps/anchor/icon.svg" width="48" height="48" alt=""> | [Anchor](./apps/anchor) | Notes that sync between your devices. |
| <img src="./apps/any-sync-bundle/icon.svg" width="48" height="48" alt=""> | [any-sync-bundle](./apps/any-sync-bundle) | A sync server for the Anytype app. |
| <img src="./apps/drawio/icon.svg" width="48" height="48" alt=""> | [draw.io](./apps/drawio) | Draw diagrams and flowcharts in the browser. |
| <img src="./apps/excalidash/icon.svg" width="48" height="48" alt=""> | [ExcaliDash](./apps/excalidash) | A place to organize and share Excalidraw drawings. |
| <img src="./apps/excalidraw/icon.svg" width="48" height="48" alt=""> | [Excalidraw](./apps/excalidraw) | A virtual whiteboard with a hand-drawn look. |
| <img src="./apps/excaliself/icon.svg" width="48" height="48" alt=""> | [Excaliself](./apps/excaliself) | Excalidraw with accounts, folders and live collaboration. |
| <img src="./apps/flatnotes/icon.svg" width="48" height="48" alt=""> | [flatnotes](./apps/flatnotes) | Notes as plain Markdown files, with no database. |
| <img src="./apps/hammer/icon.svg" width="48" height="48" alt=""> | [Hammer Sync Server](./apps/hammer) | Syncs the Hammer story editor between devices. |
| <img src="./apps/hedgedoc/icon.svg" width="48" height="48" alt=""> | [HedgeDoc](./apps/hedgedoc) | Write markdown notes together, live. |
| <img src="./apps/joplin/icon.svg" width="48" height="48" alt=""> | [Joplin](./apps/joplin) | Joplin, in your browser. |
| <img src="./apps/kept/icon.png" width="48" height="48" alt=""> | [Kept](./apps/kept) | Google Keep-style notes that sync across your devices. |
| <img src="./apps/memos/icon.svg" width="48" height="48" alt=""> | [Memos](./apps/memos) | A simple place for quick notes. |
| <img src="./apps/obsidian/icon.svg" width="48" height="48" alt=""> | [Obsidian](./apps/obsidian) | The Obsidian note app, in your browser. |
| <img src="./apps/paraph/icon.svg" width="48" height="48" alt=""> | [Paraph](./apps/paraph) | Write Markdown documents together. |
| <img src="./apps/trilium/icon.svg" width="48" height="48" alt=""> | [Trilium Notes](./apps/trilium) | A tree of notes for building a personal knowledge base. |
| <img src="./apps/zennotes/icon.png" width="48" height="48" alt=""> | [ZenNotes](./apps/zennotes) | Markdown notes in plain files, keyboard first. |

#### Wikis (6)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/bookstack/icon.svg" width="48" height="48" alt=""> | [BookStack](./apps/bookstack) | A wiki organised like a library of books. |
| <img src="./apps/docmost/icon.svg" width="48" height="48" alt=""> | [Docmost](./apps/docmost) | A wiki that a team writes together, live. |
| <img src="./apps/dokuwiki/icon.svg" width="48" height="48" alt=""> | [DokuWiki](./apps/dokuwiki) | A wiki kept in plain text files. |
| <img src="./apps/outline/icon.svg" width="48" height="48" alt=""> | [Outline](./apps/outline) | A fast, collaborative knowledge base for your team. |
| <img src="./apps/oxynote/icon.svg" width="48" height="48" alt=""> | [Oxynote](./apps/oxynote) | A technical wiki with live charts and logs inside the pages. |
| <img src="./apps/wikijs/icon.svg" width="48" height="48" alt=""> | [Wiki.js](./apps/wikijs) | A modern wiki with a fast editor and a clean look. |

#### Bookmarks & Link Sharing (6)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/faved/icon.svg" width="48" height="48" alt=""> | [Faved](./apps/faved) | A simple place to save bookmarks. |
| <img src="./apps/karakeep/icon.svg" width="48" height="48" alt=""> | [Karakeep](./apps/karakeep) | Save and search your bookmarks. |
| <img src="./apps/linkbreeze/icon.svg" width="48" height="48" alt=""> | [LinkBreeze](./apps/linkbreeze) | Link-in-bio pages you host yourself. |
| <img src="./apps/linkstack/icon.svg" width="48" height="48" alt=""> | [LinkStack](./apps/linkstack) | One page with all your links. |
| <img src="./apps/linkwarden/icon.svg" width="48" height="48" alt=""> | [Linkwarden](./apps/linkwarden) | Save links and keep a copy of every page. |
| <img src="./apps/readeck/icon.svg" width="48" height="48" alt=""> | [Readeck](./apps/readeck) | Saves web pages to read later, with highlights. |

#### Learning and Courses (1)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/anki/icon.svg" width="48" height="48" alt=""> | [Anki](./apps/anki) | A sync server for your Anki flashcards. |

#### Knowledge Management Tools (2)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/raneto/icon.svg" width="48" height="48" alt=""> | [Raneto](./apps/raneto) | A knowledge base made of Markdown files. |
| <img src="./apps/zotero/icon.svg" width="48" height="48" alt=""> | [Zotero](./apps/zotero) | Zotero, in your browser. |

### Communication

#### Communication (14)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/jitsi-meet/icon.svg" width="48" height="48" alt=""> | [Jitsi Meet](./apps/jitsi-meet) | Video meetings in the browser, on your own server. |

##### Chat & Team Messaging (5)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/ferdium-server/icon.svg" width="48" height="48" alt=""> | [Ferdium Server](./apps/ferdium-server) | A sync server for the Ferdium app. |
| <img src="./apps/gotify/icon.svg" width="48" height="48" alt=""> | [Gotify](./apps/gotify) | A simple server for sending and receiving push notifications. |
| <img src="./apps/mattermost/icon.svg" width="48" height="48" alt=""> | [Mattermost](./apps/mattermost) | Team chat for secure collaboration. |
| <img src="./apps/ntfy/icon.svg" width="48" height="48" alt=""> | [ntfy](./apps/ntfy) | Send notifications to your phone. |
| <img src="./apps/vaultzap/icon.svg" width="48" height="48" alt=""> | [VaultZap](./apps/vaultzap) | Browse your exported WhatsApp chats. |

##### Mail Transfer Agents (1)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/postfix/icon.svg" width="48" height="48" alt=""> | [Postfix](./apps/postfix) | Sends email on behalf of your other apps. |

##### Mailing Lists & Newsletters (1)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/listmonk/icon.svg" width="48" height="48" alt=""> | [listmonk](./apps/listmonk) | Send newsletters to your mailing lists. |

##### Webmail (1)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/thunderbird/icon.svg" width="48" height="48" alt=""> | [Thunderbird](./apps/thunderbird) | Thunderbird, in your browser. |

##### IRC (3)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/ngircd/icon.svg" width="48" height="48" alt=""> | [ngIRCd](./apps/ngircd) | A small IRC server. |
| <img src="./apps/thelounge/icon.svg" width="48" height="48" alt=""> | [The Lounge](./apps/thelounge) | A web IRC client that stays connected. |
| <img src="./apps/znc/icon.png" width="48" height="48" alt=""> | [ZNC](./apps/znc) | An IRC bouncer that keeps you online. |

##### Social Networks & Forums (2)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/mastodon/icon.svg" width="48" height="48" alt=""> | [Mastodon](./apps/mastodon) | A federated social network. |
| <img src="./apps/postiz/icon.svg" width="48" height="48" alt=""> | [Postiz](./apps/postiz) | Schedule your social media posts. |

#### Calendar & Contacts (3)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/baikal/icon.svg" width="48" height="48" alt=""> | [Baikal](./apps/baikal) | A CalDAV and CardDAV server. |
| <img src="./apps/keeper/icon.svg" width="48" height="48" alt=""> | [Keeper.sh](./apps/keeper) | Keeps your calendars in sync with each other. |
| <img src="./apps/radicale/icon.svg" width="48" height="48" alt=""> | [Radicale](./apps/radicale) | A calendar and contacts server. |

### Work & business

#### Automation (9)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/activepieces/icon.svg" width="48" height="48" alt=""> | [Activepieces](./apps/activepieces) | Automate tasks between your apps. |
| <img src="./apps/apprise-api/icon.svg" width="48" height="48" alt=""> | [Apprise API](./apps/apprise-api) | Sends notifications to many services. |
| <img src="./apps/changedetection/icon.svg" width="48" height="48" alt=""> | [changedetection.io](./apps/changedetection) | Tells you when a web page changes. |
| <img src="./apps/flexget/icon.png" width="48" height="48" alt=""> | [FlexGet](./apps/flexget) | Automates downloads from feeds and lists. |
| <img src="./apps/n8n/icon.svg" width="48" height="48" alt=""> | [n8n](./apps/n8n) | Automate tasks between your apps. |
| <img src="./apps/node-red/icon.svg" width="48" height="48" alt=""> | [Node-RED](./apps/node-red) | Automate things by connecting blocks. |
| <img src="./apps/openwa/icon.svg" width="48" height="48" alt=""> | [OpenWA](./apps/openwa) | Send WhatsApp messages from your other apps. |
| <img src="./apps/semaphore/icon.svg" width="48" height="48" alt=""> | [Semaphore UI](./apps/semaphore) | A web UI to run Ansible, Terraform and scripts. |
| <img src="./apps/stealthy-auto-browse/icon.svg" width="48" height="48" alt=""> | [Stealthy Auto Browse](./apps/stealthy-auto-browse) | A stealth browser that an HTTP API or an AI agent drives. |

#### Tasks & To-do Lists (7)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/beaverhabits/icon.svg" width="48" height="48" alt=""> | [Beaver Habits](./apps/beaverhabits) | A simple habit tracker. |
| <img src="./apps/donetick/icon.svg" width="48" height="48" alt=""> | [Donetick](./apps/donetick) | Keep track of household chores. |
| <img src="./apps/jotty/icon.svg" width="48" height="48" alt=""> | [Jotty](./apps/jotty) | Self-hosted checklists and notes. |
| <img src="./apps/opentodo/icon.svg" width="48" height="48" alt=""> | [OpenTodo](./apps/opentodo) | Your tasks, on your own server. |
| <img src="./apps/planka/icon.svg" width="48" height="48" alt=""> | [Planka](./apps/planka) | A kanban board for projects and teams. |
| <img src="./apps/super-productivity/icon.svg" width="48" height="48" alt=""> | [Super Productivity](./apps/super-productivity) | To-do list with time tracking and focus. |
| <img src="./apps/vikunja/icon.svg" width="48" height="48" alt=""> | [Vikunja](./apps/vikunja) | A to-do list for tasks and projects. |

#### Ticketing (4)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/chatwoot/icon.svg" width="48" height="48" alt=""> | [Chatwoot](./apps/chatwoot) | Answer customers from one inbox. |
| <img src="./apps/compdesk/icon.png" width="48" height="48" alt=""> | [CompDesk](./apps/compdesk) | A light help desk and ticketing system. |
| <img src="./apps/libredesk/icon.png" width="48" height="48" alt=""> | [Libredesk](./apps/libredesk) | A support desk with a shared inbox and live chat. |
| <img src="./apps/quackback/icon.svg" width="48" height="48" alt=""> | [Quackback](./apps/quackback) | Customer feedback, support inbox, roadmap and changelog. |

#### Polls & Events (5)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/formbricks/icon.svg" width="48" height="48" alt=""> | [Formbricks](./apps/formbricks) | Surveys and in-product feedback you host yourself. |
| <img src="./apps/heyform/icon.svg" width="48" height="48" alt=""> | [HeyForm](./apps/heyform) | Build forms, surveys and quizzes without code. |
| <img src="./apps/hi-events/icon.svg" width="48" height="48" alt=""> | [Hi.Events](./apps/hi-events) | Event management and ticket selling. |
| <img src="./apps/limesurvey/icon.svg" width="48" height="48" alt=""> | [LimeSurvey](./apps/limesurvey) | Online surveys with many question types. |
| <img src="./apps/opnform/icon.svg" width="48" height="48" alt=""> | [OpnForm](./apps/opnform) | A form builder: surveys, quizzes and sign-ups. |

#### Time Tracking (1)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/kimai/icon.svg" width="48" height="48" alt=""> | [Kimai](./apps/kimai) | Time tracking for freelancers and teams. |

#### Booking & Scheduling (1)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/openresto/icon.svg" width="48" height="48" alt=""> | [OpenResto](./apps/openresto) | Table booking for restaurants, bars and cafes. |

#### Resource Planning (2)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/odoo/icon.svg" width="48" height="48" alt=""> | [Odoo](./apps/odoo) | The open source business suite. |
| <img src="./apps/torqvoice/icon.svg" width="48" height="48" alt=""> | [Torqvoice](./apps/torqvoice) | Workshop management for car service shops. |

#### CRM (2)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/monica/icon.svg" width="48" height="48" alt=""> | [Monica](./apps/monica) | Remember the people in your life. |
| <img src="./apps/twenty/icon.webp" width="48" height="48" alt=""> | [Twenty](./apps/twenty) | Keep track of customers and deals. |

### Home & life

#### Miscellaneous (8)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/convertx/icon.svg" width="48" height="48" alt=""> | [ConvertX](./apps/convertx) | Convert files between 1000+ formats. |
| <img src="./apps/favicons/icon.svg" width="48" height="48" alt=""> | [Favicons](./apps/favicons) | Returns the logo of any website as a small SVG. |
| <img src="./apps/instagram-monitor/icon.svg" width="48" height="48" alt=""> | [Instagram Monitor](./apps/instagram-monitor) | Watches Instagram profiles and shows their activity. |
| <img src="./apps/libretranslate/icon.svg" width="48" height="48" alt=""> | [LibreTranslate](./apps/libretranslate) | A translation service that runs on your own server. |
| <img src="./apps/lubelogger/icon.svg" width="48" height="48" alt=""> | [LubeLogger](./apps/lubelogger) | Track maintenance for your vehicles. |
| <img src="./apps/may/icon.svg" width="48" height="48" alt=""> | [May](./apps/may) | Fuel, costs and maintenance for your vehicles. |
| <img src="./apps/ododash/icon.svg" width="48" height="48" alt=""> | [OdoDash](./apps/ododash) | A vehicle dashboard for fuel, costs and trips. |
| <img src="./apps/omni-tools/icon.png" width="48" height="48" alt=""> | [Omni Tools](./apps/omni-tools) | Handy tools that run in your browser. |

#### Money & Budgeting (12)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/actual-budget/icon.svg" width="48" height="48" alt=""> | [Actual Budget](./apps/actual-budget) | A simple tool to plan and track your money. |
| <img src="./apps/financial-dashboard/icon.svg" width="48" height="48" alt=""> | [Financial Dashboard](./apps/financial-dashboard) | A phone-friendly dashboard for Firefly III. |
| <img src="./apps/firefly-iii/icon.svg" width="48" height="48" alt=""> | [Firefly III](./apps/firefly-iii) | Track your money, budgets and bills yourself. |
| <img src="./apps/ghostfolio/icon.svg" width="48" height="48" alt=""> | [Ghostfolio](./apps/ghostfolio) | Track stocks, ETFs and crypto in one portfolio. |
| <img src="./apps/inkvoice/icon.svg" width="48" height="48" alt=""> | [Inkvoice](./apps/inkvoice) | Invoices, quotes and online payments for freelancers. |
| <img src="./apps/invio/icon.svg" width="48" height="48" alt=""> | [Invio](./apps/invio) | Create and track invoices. |
| <img src="./apps/invoiceninja/icon.svg" width="48" height="48" alt=""> | [Invoice Ninja](./apps/invoiceninja) | Invoicing, quotes and expenses for freelancers and small businesses. |
| <img src="./apps/securo/icon.svg" width="48" height="48" alt=""> | [Securo](./apps/securo) | A personal finance manager with bank sync. |
| <img src="./apps/sure/icon.svg" width="48" height="48" alt=""> | [Sure](./apps/sure) | A personal finance app for accounts and budgets. |
| <img src="./apps/wallos/icon.svg" width="48" height="48" alt=""> | [Wallos](./apps/wallos) | Keep track of your subscriptions and what they cost. |
| <img src="./apps/wealthfolio/icon.svg" width="48" height="48" alt=""> | [Wealthfolio](./apps/wealthfolio) | Track your investments without handing over your data. |
| <img src="./apps/zublo/icon.svg" width="48" height="48" alt=""> | [Zublo](./apps/zublo) | Track your subscriptions and what they cost. |

#### Home Automation & IoT (6)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/esphome/icon.svg" width="48" height="48" alt=""> | [ESPHome](./apps/esphome) | Build firmware for ESP32 and ESP8266 devices. |
| <img src="./apps/faster-whisper/icon.svg" width="48" height="48" alt=""> | [Faster Whisper](./apps/faster-whisper) | Offline speech-to-text for Home Assistant. |
| <img src="./apps/home-assistant/icon.svg" width="48" height="48" alt=""> | [Home Assistant](./apps/home-assistant) | Control all your smart home devices in one place. |
| <img src="./apps/homebridge/icon.svg" width="48" height="48" alt=""> | [Homebridge](./apps/homebridge) | Adds smart devices to Apple HomeKit. |
| <img src="./apps/piper/icon.svg" width="48" height="48" alt=""> | [Piper](./apps/piper) | Offline text-to-speech for Home Assistant. |
| <img src="./apps/zigbee2mqtt/icon.svg" width="48" height="48" alt=""> | [Zigbee2MQTT](./apps/zigbee2mqtt) | Use Zigbee devices without the maker's hub. |

#### Maps & GPS (4)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/fmd-server/icon.svg" width="48" height="48" alt=""> | [FMD Server](./apps/fmd-server) | Find your Android phone from the browser. |
| <img src="./apps/owntracks/icon.svg" width="48" height="48" alt=""> | [OwnTracks](./apps/owntracks) | Track your location from your phone. |
| <img src="./apps/reitti/icon.png" width="48" height="48" alt=""> | [Reitti](./apps/reitti) | Your location history, with visits, trips and places. |
| <img src="./apps/traccar/icon.svg" width="48" height="48" alt=""> | [Traccar](./apps/traccar) | Track vehicles and devices by GPS. |

#### Inventory Management (6)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/attic/icon.svg" width="48" height="48" alt=""> | [Attic](./apps/attic) | Home inventory: track everything, lose nothing. |
| <img src="./apps/catalogit/icon.svg" width="48" height="48" alt=""> | [CatalogIT](./apps/catalogit) | Track an IT team's hardware and software. |
| <img src="./apps/grocy/icon.svg" width="48" height="48" alt=""> | [Grocy](./apps/grocy) | Groceries, stock and chores for the household. |
| <img src="./apps/homebox/icon.svg" width="48" height="48" alt=""> | [HomeBox](./apps/homebox) | Keep an inventory of everything you own. |
| <img src="./apps/koffan/icon.webp" width="48" height="48" alt=""> | [Koffan](./apps/koffan) | A shared shopping list. |
| <img src="./apps/rackpad/icon.svg" width="48" height="48" alt=""> | [Rackpad](./apps/rackpad) | Inventory of racks, devices and networks. |

#### Recipe Management (2)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/cookcli/icon.svg" width="48" height="48" alt=""> | [CookCLI](./apps/cookcli) | Keep your recipes as plain text files. |
| <img src="./apps/mealie/icon.svg" width="48" height="48" alt=""> | [Mealie](./apps/mealie) | Recipes, meal plans and shopping lists for the household. |

#### Health and Fitness (4)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/babybuddy/icon.png" width="48" height="48" alt=""> | [Baby Buddy](./apps/babybuddy) | Tracks your baby's sleep and feedings. |
| <img src="./apps/opengym/icon.svg" width="48" height="48" alt=""> | [openGym](./apps/opengym) | A gym and body-weight tracker: routines and workouts. |
| <img src="./apps/optistack/icon.svg" width="48" height="48" alt=""> | [OptiStack](./apps/optistack) | Track supplements and check for interactions. |
| <img src="./apps/wger/icon.svg" width="48" height="48" alt=""> | [wger](./apps/wger) | Plan and track your workouts. |

#### Manufacturing (5)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/freecad/icon.svg" width="48" height="48" alt=""> | [FreeCAD](./apps/freecad) | FreeCAD, in your browser. |
| <img src="./apps/kicad/icon.png" width="48" height="48" alt=""> | [KiCad](./apps/kicad) | KiCad, in your browser. |
| <img src="./apps/manyfold/icon.svg" width="48" height="48" alt=""> | [Manyfold](./apps/manyfold) | Organizes your 3D printing models. |
| <img src="./apps/octoprint/icon.svg" width="48" height="48" alt=""> | [OctoPrint](./apps/octoprint) | The web interface for your 3D printer. |
| <img src="./apps/thingport/icon.svg" width="48" height="48" alt=""> | [Thingport](./apps/thingport) | Keep your 3D print models in one library. |

#### Password Managers (3)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/keepassxc/icon.svg" width="48" height="48" alt=""> | [KeePassXC](./apps/keepassxc) | KeePassXC, in your browser. |
| <img src="./apps/passbolt/icon.svg" width="48" height="48" alt=""> | [Passbolt](./apps/passbolt) | A password manager for teams. |
| <img src="./apps/vaultwarden/icon.svg" width="48" height="48" alt=""> | [Vaultwarden](./apps/vaultwarden) | A password manager you host yourself. |

#### Video Surveillance (1)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/frigate/icon.svg" width="48" height="48" alt=""> | [Frigate](./apps/frigate) | A security camera recorder that spots people and objects. |

#### Travel Organization (2)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/adventurelog/icon.svg" width="48" height="48" alt=""> | [AdventureLog](./apps/adventurelog) | A travel log for your trips and places. |
| <img src="./apps/trek/icon.svg" width="48" height="48" alt=""> | [TREK](./apps/trek) | Plan trips together. |

### Web & publishing

#### Content Management Systems (3)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/docusaurus/icon.svg" width="48" height="48" alt=""> | [Docusaurus](./apps/docusaurus) | Write a documentation site and see it live. |
| <img src="./apps/grav/icon.svg" width="48" height="48" alt=""> | [Grav](./apps/grav) | A website without a database. |
| <img src="./apps/wordpress/icon.svg" width="48" height="48" alt=""> | [WordPress](./apps/wordpress) | The website and blog platform. |

#### Analytics (3)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/ackee/icon.svg" width="48" height="48" alt=""> | [Ackee](./apps/ackee) | Website statistics without tracking people. |
| <img src="./apps/tirreno/icon.svg" width="48" height="48" alt=""> | [tirreno](./apps/tirreno) | Watches your app's users for fraud and abuse. |
| <img src="./apps/umami/icon.svg" width="48" height="48" alt=""> | [Umami](./apps/umami) | Simple, privacy-friendly web analytics. |

#### Search Engines (4)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/diskover/icon.svg" width="48" height="48" alt=""> | [Diskover](./apps/diskover) | Index and search the files of a disk. |
| <img src="./apps/searxng/icon.svg" width="48" height="48" alt=""> | [SearXNG](./apps/searxng) | Search the web without being tracked. |
| <img src="./apps/typesense/icon.svg" width="48" height="48" alt=""> | [Typesense](./apps/typesense) | A fast search engine for your own apps. |
| <img src="./apps/vane/icon.png" width="48" height="48" alt=""> | [Vane](./apps/vane) | Ask questions, get answers with sources. |

#### Blogging Platforms (2)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/ech0/icon.svg" width="48" height="48" alt=""> | [Ech0](./apps/ech0) | A personal microblog for your own ideas. |
| <img src="./apps/ghost/icon.webp" width="48" height="48" alt=""> | [Ghost](./apps/ghost) | A blog and newsletter platform. |

#### URL Shorteners (2)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/shlink/icon.svg" width="48" height="48" alt=""> | [Shlink](./apps/shlink) | Your own link shortener, with visit statistics. |
| <img src="./apps/slash/icon.svg" width="48" height="48" alt=""> | [Slash](./apps/slash) | Short names for the links you use. |

### Dev & infrastructure

#### Software Development (16)

##### API Management (2)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/hoppscotch/icon.svg" width="48" height="48" alt=""> | [Hoppscotch](./apps/hoppscotch) | Test APIs from the browser. |
| <img src="./apps/supertokens/icon.svg" width="48" height="48" alt=""> | [SuperTokens](./apps/supertokens) | The authentication core that your own backend talks to. |

##### IDEs & Dev Tools (9)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/code-server/icon.png" width="48" height="48" alt=""> | [code-server](./apps/code-server) | VS Code in the browser, on your own server. |
| <img src="./apps/gitea-runner/icon.svg" width="48" height="48" alt=""> | [Gitea Runner](./apps/gitea-runner) | Runs the automated workflows of your Gitea. |
| <img src="./apps/glitchtip/icon.svg" width="48" height="48" alt=""> | [GlitchTip](./apps/glitchtip) | Sentry-compatible error tracking, uptime and logs. |
| <img src="./apps/hishtory-server/icon.svg" width="48" height="48" alt=""> | [hiSHtory Server](./apps/hishtory-server) | Syncs your shell history between machines. |
| <img src="./apps/it-tools/icon.svg" width="48" height="48" alt=""> | [IT Tools](./apps/it-tools) | Handy tools for developers, in the browser. |
| <img src="./apps/jupyterlab/icon.svg" width="48" height="48" alt=""> | [JupyterLab](./apps/jupyterlab) | Notebooks to run Python and write up the results. |
| <img src="./apps/phase/icon.svg" width="48" height="48" alt=""> | [Phase](./apps/phase) | Secrets and API keys for your apps, self-hosted. |
| <img src="./apps/toolbx/icon.png" width="48" height="48" alt=""> | [Toolbx](./apps/toolbx) | Throwaway Linux shells for trying things. |
| <img src="./apps/vscodium/icon.svg" width="48" height="48" alt=""> | [VSCodium](./apps/vscodium) | VSCodium, in your browser. |

##### Project Management (3)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/forgejo/icon.svg" width="48" height="48" alt=""> | [Forgejo](./apps/forgejo) | A self-hosted Git forge. |
| <img src="./apps/gitea/icon.svg" width="48" height="48" alt=""> | [Gitea](./apps/gitea) | A simple Git server for your code. |
| <img src="./apps/plane/icon.svg" width="48" height="48" alt=""> | [Plane](./apps/plane) | Plan projects with issues and cycles. |

##### Testing (2)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/docker-android/icon.png" width="48" height="48" alt=""> | [Docker Android](./apps/docker-android) | An Android emulator you drive over ADB. |
| <img src="./apps/mailpit/icon.svg" width="48" height="48" alt=""> | [Mailpit](./apps/mailpit) | Catches the emails your apps send so you can read them. |

#### Self-Hosting Platforms (23)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/beszel/icon.svg" width="48" height="48" alt=""> | [Beszel](./apps/beszel) | Shows how busy your server is. |
| <img src="./apps/checkmate/icon.svg" width="48" height="48" alt=""> | [Checkmate](./apps/checkmate) | Uptime and server monitoring with status pages. |
| <img src="./apps/chromeos/icon.svg" width="48" height="48" alt=""> | [ChromeOS Flex](./apps/chromeos) | ChromeOS Flex in a container. |
| <img src="./apps/dozzle/icon.svg" width="48" height="48" alt=""> | [Dozzle](./apps/dozzle) | Read your containers' logs in the browser. |
| <img src="./apps/glances/icon.svg" width="48" height="48" alt=""> | [Glances](./apps/glances) | A system monitor in the browser. |
| <img src="./apps/grafana/icon.svg" width="48" height="48" alt=""> | [Grafana](./apps/grafana) | Charts and dashboards for your data. |
| <img src="./apps/healthchecks/icon.svg" width="48" height="48" alt=""> | [Healthchecks](./apps/healthchecks) | Tells you when a cron job stops running. |
| <img src="./apps/infradeck/icon.svg" width="48" height="48" alt=""> | [Infradeck](./apps/infradeck) | Monitor your machines and containers. |
| <img src="./apps/lunalytics/icon.svg" width="48" height="48" alt=""> | [Lunalytics](./apps/lunalytics) | Uptime monitoring with status pages. |
| <img src="./apps/macos/icon.svg" width="48" height="48" alt=""> | [macOS](./apps/macos) | macOS in a container, seen in the browser. |
| <img src="./apps/netdata/icon.svg" width="48" height="48" alt=""> | [Netdata](./apps/netdata) | Real-time monitoring with per-second charts. |
| <img src="./apps/prometheus/icon.svg" width="48" height="48" alt=""> | [Prometheus](./apps/prometheus) | Collects numbers about how your services run. |
| <img src="./apps/proxmox/icon.svg" width="48" height="48" alt=""> | [Proxmox VE](./apps/proxmox) | Try the Proxmox virtualization system. |
| <img src="./apps/qemu/icon.svg" width="48" height="48" alt=""> | [QEMU](./apps/qemu) | Linux or any ISO in a container, seen in the browser. |
| <img src="./apps/dsm/icon.svg" width="48" height="48" alt=""> | [Synology DSM](./apps/dsm) | Synology DSM in a container. |
| <img src="./apps/traceway/icon.svg" width="48" height="48" alt=""> | [Traceway](./apps/traceway) | OpenTelemetry-native logs, traces, metrics and errors. |
| <img src="./apps/umbrel/icon.svg" width="48" height="48" alt=""> | [Umbrel](./apps/umbrel) | umbrelOS and its app store, in an engine of its own. |
| <img src="./apps/uptime-kuma/icon.svg" width="48" height="48" alt=""> | [Uptime Kuma](./apps/uptime-kuma) | Tells you when a service goes down. |
| <img src="./apps/windows/icon.svg" width="48" height="48" alt=""> | [Windows](./apps/windows) | Windows in a container, seen in the browser. |
| <img src="./apps/windows-arm/icon.svg" width="48" height="48" alt=""> | [Windows ARM](./apps/windows-arm) | Windows for ARM in a container. |
| <img src="./apps/wud/icon.svg" width="48" height="48" alt=""> | [WUD (What's Up Docker)](./apps/wud) | Tells you when your containers have updates. |
| <img src="./apps/zabbix/icon.svg" width="48" height="48" alt=""> | [Zabbix](./apps/zabbix) | Monitors your servers and network. |
| <img src="./apps/zima/icon.svg" width="48" height="48" alt=""> | [ZimaOS](./apps/zima) | ZimaOS, a home server system, in a container. |

#### Pastebins (2)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/opengist/icon.svg" width="48" height="48" alt=""> | [Opengist](./apps/opengist) | Your own Gist: share snippets as Git repos. |
| <img src="./apps/privatebin/icon.svg" width="48" height="48" alt=""> | [PrivateBin](./apps/privatebin) | A pastebin where the server knows nothing. |

#### Database Management (3)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/influxdb/icon.svg" width="48" height="48" alt=""> | [InfluxDB](./apps/influxdb) | A time-series database for metrics and sensors. |
| <img src="./apps/nocodb/icon.svg" width="48" height="48" alt=""> | [NocoDB](./apps/nocodb) | A spreadsheet-like interface for your databases. |
| <img src="./apps/phpmyadmin/icon.svg" width="48" height="48" alt=""> | [phpMyAdmin](./apps/phpmyadmin) | Manage MySQL and MariaDB in the browser. |

#### Personal Dashboards (6)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/casa/icon.svg" width="48" height="48" alt=""> | [CasaOS](./apps/casa) | A home server dashboard. |
| <img src="./apps/dashy/icon.png" width="48" height="48" alt=""> | [Dashy](./apps/dashy) | A customizable start page for your services. |
| <img src="./apps/glance/icon.svg" width="48" height="48" alt=""> | [Glance](./apps/glance) | A feed and dashboard in one page. |
| <img src="./apps/heimdall/icon.svg" width="48" height="48" alt=""> | [Heimdall](./apps/heimdall) | A start page of links to your apps. |
| <img src="./apps/homarr/icon.svg" width="48" height="48" alt=""> | [Homarr](./apps/homarr) | A dashboard with a drag-and-drop editor. |
| <img src="./apps/homepage/icon.svg" width="48" height="48" alt=""> | [homepage](./apps/homepage) | A start page for your home server. |

#### Web Servers (1)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/nginx/icon.svg" width="48" height="48" alt=""> | [nginx](./apps/nginx) | A web server for static files. |

#### Generative AI (9)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/agent-zero/icon.svg" width="48" height="48" alt=""> | [Agent Zero](./apps/agent-zero) | An AI agent that works in a Linux of its own. |
| <img src="./apps/anything-llm/icon.svg" width="48" height="48" alt=""> | [AnythingLLM](./apps/anything-llm) | Chat with your documents using any AI model. |
| <img src="./apps/comfyui/icon.svg" width="48" height="48" alt=""> | [ComfyUI](./apps/comfyui) | Generate images and video from a graph of nodes. |
| <img src="./apps/hermes-agent/icon.svg" width="48" height="48" alt=""> | [Hermes Agent](./apps/hermes-agent) | A personal AI assistant. |
| <img src="./apps/librechat/icon.svg" width="48" height="48" alt=""> | [LibreChat](./apps/librechat) | A chat interface for many AI providers, in one place. |
| <img src="./apps/ollama/icon.svg" width="48" height="48" alt=""> | [Ollama](./apps/ollama) | Run large language models on your own machine. |
| <img src="./apps/open-notebook/icon.svg" width="48" height="48" alt=""> | [Open Notebook](./apps/open-notebook) | Study your documents with AI, like NotebookLM. |
| <img src="./apps/openwebui/icon.svg" width="48" height="48" alt=""> | [Open WebUI](./apps/openwebui) | A chat interface for AI models. |
| <img src="./apps/overtchat/icon.svg" width="48" height="48" alt=""> | [OvertChat](./apps/overtchat) | A simpler self-hosted chat for your own models. |

#### Remote Access (12)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/bield/icon.svg" width="48" height="48" alt=""> | [Bield](./apps/bield) | A control plane for every machine on your tailnet. |
| <img src="./apps/cjdns/icon.svg" width="48" height="48" alt=""> | [cjdns](./apps/cjdns) | An encrypted IPv6 mesh network node. |
| <img src="./apps/gluetun/icon.svg" width="48" height="48" alt=""> | [Gluetun](./apps/gluetun) | A VPN client container for other containers. |
| <img src="./apps/headscale/icon.svg" width="48" height="48" alt=""> | [Headscale](./apps/headscale) | Your own server for a private network. |
| <img src="./apps/neko/icon.svg" width="48" height="48" alt=""> | [neko](./apps/neko) | A shared browser you can use together. |
| <img src="./apps/openssh-server/icon.png" width="48" height="48" alt=""> | [OpenSSH Server](./apps/openssh-server) | An SSH door into a container. |
| <img src="./apps/reticulum/icon.svg" width="48" height="48" alt=""> | [Reticulum](./apps/reticulum) | A mesh network stack that works over any link. |
| <img src="./apps/rustdesk/icon.svg" width="48" height="48" alt=""> | [RustDesk](./apps/rustdesk) | RustDesk, in your browser. |
| <img src="./apps/tsdproxy/icon.svg" width="48" height="48" alt=""> | [tsdproxy](./apps/tsdproxy) | Puts your apps on your tailnet automatically. |
| <img src="./apps/webtop/icon.png" width="48" height="48" alt=""> | [Webtop](./apps/webtop) | Webtop, in your browser. |
| <img src="./apps/yggdrasil/icon.svg" width="48" height="48" alt=""> | [Yggdrasil](./apps/yggdrasil) | An encrypted IPv6 mesh network node. |
| <img src="./apps/zerotier/icon.svg" width="48" height="48" alt=""> | [ZeroTier](./apps/zerotier) | A ZeroTier node for your virtual networks. |

#### Network Utilities (13)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/authentik/icon.svg" width="48" height="48" alt=""> | [Authentik](./apps/authentik) | A login and single sign-on server. |
| <img src="./apps/cups/icon.svg" width="48" height="48" alt=""> | [CUPS](./apps/cups) | A print server for the printers of your network. |
| <img src="./apps/fcaptcha/icon.svg" width="48" height="48" alt=""> | [FCaptcha](./apps/fcaptcha) | A self-hosted invisible CAPTCHA that spots AI agents. |
| <img src="./apps/lan-orangutan/icon.svg" width="48" height="48" alt=""> | [LAN Orangutan](./apps/lan-orangutan) | Find the devices on your network. |
| <img src="./apps/ldap-auth/icon.svg" width="48" height="48" alt=""> | [LDAP Auth](./apps/ldap-auth) | A login page and LDAP check for nginx. |
| <img src="./apps/librenms/icon.svg" width="48" height="48" alt=""> | [LibreNMS](./apps/librenms) | Network monitoring by SNMP: devices, graphs and alerts. |
| <img src="./apps/librespeed/icon.svg" width="48" height="48" alt=""> | [LibreSpeed](./apps/librespeed) | A speed test of your own network. |
| <img src="./apps/netbootxyz/icon.svg" width="48" height="48" alt=""> | [netboot.xyz](./apps/netbootxyz) | Install an operating system over the network. |
| <img src="./apps/netbox/icon.svg" width="48" height="48" alt=""> | [NetBox](./apps/netbox) | The source of truth for your network and its devices. |
| <img src="./apps/smokeping/icon.png" width="48" height="48" alt=""> | [SmokePing](./apps/smokeping) | Graphs network latency and packet loss. |
| <img src="./apps/speedtest-tracker/icon.svg" width="48" height="48" alt=""> | [Speedtest Tracker](./apps/speedtest-tracker) | Measures your internet speed over time. |
| <img src="./apps/upsnap/icon.png" width="48" height="48" alt=""> | [UpSnap](./apps/upsnap) | Wake the machines on your network from the browser. |
| <img src="./apps/whoami/icon.svg" width="48" height="48" alt=""> | [whoami](./apps/whoami) | Shows the request it got: host, IP and headers. |

#### Proxy (5)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/haproxy-manager/icon.svg" width="48" height="48" alt=""> | [HAProxy Manager](./apps/haproxy-manager) | A web UI for HAProxy and its certificates. |
| <img src="./apps/nginx-proxy-manager/icon.svg" width="48" height="48" alt=""> | [Nginx Proxy Manager](./apps/nginx-proxy-manager) | A reverse proxy with a web UI and Let's Encrypt. |
| <img src="./apps/swag/icon.svg" width="48" height="48" alt=""> | [SWAG](./apps/swag) | An nginx proxy with free HTTPS certificates. |
| <img src="./apps/tor/icon.svg" width="48" height="48" alt=""> | [Tor](./apps/tor) | A proxy that sends your traffic through Tor. |
| <img src="./apps/zoraxy/icon.svg" width="48" height="48" alt=""> | [Zoraxy](./apps/zoraxy) | A reverse proxy with a web UI and TLS. |

#### DNS (4)

| Logo | Application | Description |
| --- | --- | --- |
| <img src="./apps/adguardhome/icon.svg" width="48" height="48" alt=""> | [AdGuard Home](./apps/adguardhome) | Blocks ads and trackers on your whole network. |
| <img src="./apps/adguardhome-sync/icon.svg" width="48" height="48" alt=""> | [AdGuard Home Sync](./apps/adguardhome-sync) | Copies your AdGuard Home settings to another. |
| <img src="./apps/duckdns/icon.svg" width="48" height="48" alt=""> | [DuckDNS](./apps/duckdns) | Keeps your DuckDNS name on your current IP. |
| <img src="./apps/pihole/icon.svg" width="48" height="48" alt=""> | [Pi-hole](./apps/pihole) | Blocks ads and trackers for the whole network. |

<!-- services:end -->

**Nothing updates on its own.** Every image is pinned — to a version, or to a
digest where upstream publishes none — and updated by hand; see
[auto-update](./docs/auto-update.md).

## The network: Tailscale, Headscale or local only

The tailnet is part of the project, and one choice (asked by `bootstrap.sh`, changed in the panel under
**Settings → Network**, or with `qh --network`) says which:

| Choice | What you get |
| --- | --- |
| **Local only** | No tailnet. The apps open on their LAN port, tsdproxy is stopped. The simplest way. |
| **Tailscale** | The host joins a [Tailscale](https://tailscale.com) tailnet and tsdproxy gives each service its own HTTPS name, reachable from anywhere without opening a port. Vaultwarden needs it: it only decrypts the session in a secure context. |
| **Headscale** | A network of your own, with no account at a third party: the project runs [Headscale](https://headscale.net) (the `headscale` app), and the host and tsdproxy sign in to it. Headscale issues no HTTPS certificate, so the apps are served over HTTP on the tailnet (WireGuard still encrypts it) and the ones that insist on HTTPS (Vaultwarden, Actual) need the Tailscale choice. |

```bash
qh --network                                   # where things stand
qh --network local --apply
qh --network tailscale --apply
qh --network headscale --tailnet <your-tailnet> --apply     # --login-server URL if not the LAN address
```

The part that needs root on the host is never run behind your back: Tailscale is a host package (it has to *be* the
host on the network), so it is installed by `install-tailscale.sh`, which prints every command and asks before using
`sudo` (the bootstrap offers it, and **Settings → Network** has an **Install Tailscale** button that opens the server console with it):
the distro's package manager, or `transactional-update` on an immutable host (you reboot it yourself). By hand it is —

```bash
sudo transactional-update pkg install tailscale     # an immutable host; then reboot
sudo systemctl enable --now tailscaled
sudo tailscale set --operator=$USER                  # lets the panel sign the host in, without root
```

— and everything else (the login, the Headscale server, its user and key, tsdproxy's secret and `controlUrl`, the
`TAILNET` of the units, updating the apps) is the plan's steps. Under Tailscale, tsdproxy asks for a reusable auth
key from the admin console; under Headscale the project makes it. Switching changes the apps' proxied port label
(an update, which keeps the data) and is reversible: `--network local` then `--network tailscale` is the way
back.

Without a tailnet, `qh --network local` sets the rule and stops tsdproxy; the lower-level rule alone is still
`qh --set-access local`, which comments the `tsdproxy.*` labels out instead of deleting them.

## Linking the arr apps

With Sonarr, Radarr, Lidarr, Prowlarr, Bazarr and qBittorrent installed (any of them), `qh --arr-link` (dry-run; `--apply` to do it, or **Settings → Network → Link the arr apps** in the panel) introduces them to each other through their own APIs. It **only touches what is missing or still at the factory default**:

- **Folders:** `/data/torrents/{tv,movies,music}` and `/data/media/{tv,movies,music}` under the media root, one tree so an import is a hardlink; each app's root folder.
- **Imports:** renaming on, with the [TRaSH Guides](https://trash-guides.info/) scheme (Lidarr keeps its own formats), and hardlinks instead of copies.
- **Downloads:** qBittorrent as the client of each app, saving to `/data/torrents`, one category per app with its folder (automatic torrent management on). This needs its sign-in (set a password in it first; it makes a temporary one on every start until then): `QH_QBIT_USER` and `QH_QBIT_PASS` in the terminal, two fields in the panel (passed on stdin, not stored).
- **Connections:** Sonarr, Radarr and Lidarr as Prowlarr applications; Sonarr and Radarr connected to Bazarr.

Indexers, quality profiles (Recyclarr applies the TRaSH ones), subtitle languages and what to monitor stay yours to choose.

Hardlinks need every app to write as the same user: the arr apps and download clients come with `PUID=0`, which in rootless Podman is your own user. An installation made before that keeps its `.env` with `PUID=1000`; to move it, set `PUID=0` and `PGID=0`, then `podman unshare chown -R 0:0` on the media folder.

## On an ARM server

Nearly every image here publishes an `arm64` variant and installs unchanged.
Three do not, and take their service with them:

| Image | Service |
| --- | --- |
| `dockurr/macos` | `macos` |
| `dockurr/chromeos` | `chromeos` |
| `quay.io/toolbx/arch-toolbox` | `toolbx-arch` |

For the VM services what decides is the guest, not the image: KVM only
accelerates a guest of the same architecture. `windows`
is for x86_64 and `windows-arm` for ARM64.

## Documentation

| | |
| --- | --- |
| [Installing and operating](./docs/installing.md) | install, update, back up, restore, remove |
| [Recovery and migration](./docs/recovery.md) | the machine died, or you are moving hosts |
| [Sandboxes](./docs/sandboxes.md) | coding agents in a microVM of their own (`qh --sandbox`) |
| [Reference](./docs/reference.md) | where every file lives, and an annotated `.container` |
| [The app manifest](./docs/manifest.md) | `apps/<app>/app.json`: everything an app says about itself |
| [Auto-update](./docs/auto-update.md) | why nothing updates on its own |
| [Hardening, as measured](./docs/hardening.md) | what each image accepted, and the errors from what it refused |
| [Tools](./docs/tools.md) | `qh-check` and `qh-updates` |

All of it is also in Portuguese, in [`docs/pt-BR/`](./docs/pt-BR/).
