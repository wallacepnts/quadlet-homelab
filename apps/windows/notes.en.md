**My own ISO.** Choose "My own ISO" in "Which Windows". The first start stops with an error until the file is there: copy your ISO to `~/.config/containers/volumes/windows-custom/storage/custom.iso` (the folder is `windows-custom` unless you renamed the instance) and restart the app. The project then uses it and ignores `VERSION`. Prefer a URL? Set `VERSION=https://…/file.iso` in the app's variables instead.

Systems older than XP are installed unattended only from the project's own images; with your ISO the installer may ask for the steps by hand, in the browser.
