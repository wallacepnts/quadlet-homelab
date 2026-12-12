Put your photos and videos in `~/.config/containers/volumes/foldergram/gallery/`, one folder per album (subfolders are read too); the first scan runs at start and again from the admin screen. The originals are never changed.

The admin password is the generated one (the panel shows it under "Login"); the page is readable without logging in, only scanning, rebuilding and deleting need the admin. Extra locations can be mounted by hand and added under Settings → Sources.

Video is streamed as it is; the HLS transcoder (CPU only) keeps up to 2 GB of cache under `hls-cache`.
