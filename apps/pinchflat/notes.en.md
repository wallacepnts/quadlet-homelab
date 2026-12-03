**Sign in** with `admin` and the password the install shows (the panel's login button shows it again): Pinchflat has no accounts of its own, so this browser login is the only lock.

**First steps**: create a *Media Profile* (quality, subtitles, file names: the *Jellyfin* or *Plex* presets lay files out as shows), then a *Source* with the channel or playlist URL. Videos land in `youtube/` inside the media folder (`MEDIA_DATA_DIR`); add that folder as a library in Jellyfin.

**yt-dlp updates itself at each start.** YouTube changes often, and the copy inside the image is from its release; Pinchflat fetches the newest yt-dlp when it starts, so a restart is the fix when downloads start failing. The image is pinned by digest, since the project publishes its last release only as `latest`.

**Age-restricted or members-only videos** need your YouTube cookies: export them as `cookies.txt` into `config/extras/` and turn them on in the source's settings.
