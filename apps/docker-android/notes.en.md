**This is an emulator you drive from a terminal, not a page in the browser.** Once the container is healthy (the first boot takes about a minute), on this machine:

```
adb connect 127.0.0.1:5555
scrcpy
```

`scrcpy` shows the screen and takes the mouse and keyboard; `adb shell`, `adb install app.apk` and `adb exec-out screencap -p > shot.png` work as on a phone. It is Android 13 with the Google APIs (no Play Store) and a Pixel screen of 1080×1920.

- **Only this machine can reach it.** The ADB port is published on `127.0.0.1`, because the image skips ADB authentication by default. From another computer use an SSH tunnel (`ssh -L 5555:127.0.0.1:5555 <this machine>`) and connect to your own `127.0.0.1:5555`.
- **Needs `/dev/kvm`** and, as measured, about 5.4 GB of RAM at rest (the install asks for 4 GB; change `MEMORY` and `CORES` in the settings). The image takes **11 GB** of disk, plus the emulator's data.
- **Your changes stay** in the data volume across restarts. Stopping is slow (the emulator ignores the stop signal, so it is killed after the timeout); the unit clears the lock it leaves behind.
- **SELinux is off for this container.** The emulator crashes under the confinement (see the hardening notes); the other protections are on.
- Other Android versions and the Play Store image are other tags of the same image; the project has no web screen — for a browser view look at `budtmo/docker-android`.
