**First access: the password is in the log.** qBittorrent starts with the user `admin` and a temporary password it prints at each start until you set one: open the app's *Logs* in the panel and look for `A temporary password is provided for this session`. Then set your own under *Tools → Options → WebUI*.

**Downloads go to the media folder** (`MEDIA_DATA_DIR`, mounted at `/data` and at `/downloads`, the image's default save path): set *Default Save Path* to `/data/torrents` (or the folder your Sonarr and Radarr expect) so they find the files. From those apps, the address is `qbittorrent` port `8169`.

**The web port is the same on both sides** (8169): qBittorrent answers 401 to a request on a port that is not its own, so changing it means changing `QBT_WEBUI_PORT` and both sides of `PublishPort` together. Torrents use port 6882 (TCP and UDP); open it on the router for incoming peers.

**Which image**: by default the project's own (`qbittorrentofficial/qbittorrent-nox`). The custom install can choose the linuxserver.io one instead. The choice is kept: the two keep their settings in different files, so changing it later starts a new configuration.
