**Sign in** with the password the install shows (the panel's login button shows it again); there is no user name. Open it at the tailnet address: the editor's clipboard, service workers and web views only work over HTTPS.

**What stays and what does not**: the whole home folder (`/home/coder`) is a volume, so projects, settings and extensions are kept. The programs themselves are not: the image is a plain Debian with `git` and not much else (no Node, Python or compilers), the root is read-only and there is no `sudo`, so what you install in the terminal outside the home folder is gone and cannot be done. For a language toolchain, keep it under your home (a version manager, a portable binary) or use a remote container extension.

**The terminal is a shell in the container, as an unprivileged user with no capabilities**: it sees the home folder and the network of the tailnet's apps, nothing of the host. Anyone with the password can run commands there, so treat it like an SSH login.
