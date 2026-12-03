**Sign in** with `admin` and the password the install shows (the panel's login button shows it again). Open it at the tailnet address; it needs HTTPS for the install-as-app and the phone's upload.

**Getting your photos in**, three ways:
- *Upload* in the interface (the + button), for a few at a time.
- *WebDAV* at `<address>/originals/`, with the same user and password: the phone apps (PhotoSync, Cyberduck, Syncthing-style tools) can back up the camera roll straight into it. New files are indexed by themselves about 5 minutes later.
- *The import folder*: copy a batch into `~/.config/containers/volumes/photoprism/import/` and press *Library → Import*. The files are moved into `originals/` organised by year and month. The folder is the one place a plain copy from the host works; files in `originals/` are owned by your user, so you can also copy there and press *Library → Index*.

**Your photos stay ordinary files** in `originals/`; PhotoPrism keeps only its index, thumbnails and AI results in `storage/`, which it can rebuild. The panel's backup copies both, minus the thumbnail cache.

**The first indexing is slow**: each picture goes through labels and face detection on the CPU, about a second or two each on a small machine, and RAW and video take longer.
