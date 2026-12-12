Open the address on the TV and add `/splash` (the player screen); guests scan the QR code on it to queue songs. Your own songs go in `~/.config/containers/volumes/pikaraoke/songs/`.

Until you set an admin password (Information page), everyone who opens the address can control playback and shut the player down. Set it there; it is saved in `~/.config/containers/volumes/pikaraoke/data/`.

Songs come from YouTube at run time. The image is read-only, so the self-update of the downloader (yt-dlp) fails with an error in the log and the version shipped with the image is used; when YouTube changes and downloads stop, update the app to a newer image.
