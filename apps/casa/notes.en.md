**It runs in a Podman engine of its own.** CasaOS needs a container engine to install the apps of its store, and the project's way is the host's socket, which would let it control every container of your user. Here the socket is the one of `casa-engine.service` (its own storage in `~/.local/share/casa-engine`), and the CasaOS container runs in that engine too: **what you install from its store (or a compose you paste) lives there**, not in your `podman ps`, with no Quadlet, no pinned tag and no hardening of this repository. For the apps of this repository use the store (`qh-store`) or `qh`.

- **The apps publish their own ports on the host** (like `8210`), outside this repository's port table and the tailnet. Check that they do not clash.
- **Not every app of its store runs rootless**: some declare `user: 1000:1000` on an image that wants root (the Excalidraw one fails with `mkdir() "/var/cache/nginx/client_temp" failed`). A few that were tried (Memos, a compose with Whoami) worked.
- The data folder (`/DATA`) has a shared SELinux label (`:z`), so the apps it starts can write to it.

There is no tailnet address for it (the container is not on the tailnet network): open the host's address on port 8129. `qh` prints the login. On removal the engine stops with its apps; what they installed stays in `~/.local/share/casa-engine` and in the data folder until you delete them.
