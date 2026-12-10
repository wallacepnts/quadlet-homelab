Unpackerr does nothing until you turn on an app in its `.env` (`~/.config/containers/env/unpackerr.env`): remove the `#` of the Sonarr, Radarr or Lidarr block, paste the app's API key and set the folder its download client writes to (`/data/torrents` with the layout the other media apps use). The path has to be the same one Sonarr and Radarr see, which is why this container mounts the media folder at `/data` too. Restart it after editing.

The web page (port 5656) shows what it is extracting; set its password on the first visit. It also extracts a plain folder: add `UN_FOLDER_0_PATH=/data/autoextract` and `UN_FOLDER_0_INTERVAL=1s` (mounts of a container often lose the file events, hence the interval).

The image is one binary with no shell, so the unit cannot probe it from inside: systemd waits for the page to answer on the published port before it calls the start done.
