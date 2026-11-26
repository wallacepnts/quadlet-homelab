**My own ISO.** Choose "My own ISO" in "Which Windows", then pick the file on your computer: the panel sends it to the instance's storage folder (`~/.config/containers/volumes/windows-custom/storage/custom.iso`) before the install starts, and the project uses it and ignores `VERSION`. Wait for "Sent" before installing. Prefer a URL? Set `VERSION=https://…/file.iso` in the app's variables instead.

Systems older than XP are installed unattended only from the project's own images; with your ISO the installer may ask for the steps by hand, in the browser.
