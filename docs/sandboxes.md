# Sandboxes: coding agents in a microVM

A **sandbox** runs a coding agent (Claude Code, to begin with) in a container of its own **under the `krun` OCI handler** (libkrun): the
container has its own Linux kernel, still rootless. The agent sees a folder of its own, not your home; its credential is a Podman
secret, never a file in that folder. It is a function of its own and not an app of the catalog: a microVM takes no `podman exec`, so the
catalog's `HealthCmd` cannot run in it (the unit says so with `# check: ignore health`); the console is `podman attach`.

This is the terminal side of it (the engine, `sandbox.py`); the panel's page comes after. Read [the limits](#what-it-does-not-do) first.

## What you need once

`crun-krun` (the `krun` handler and libkrun): `sudo zypper in crun-krun` on Tumbleweed. On an immutable host it is `transactional-update`
and a reboot (rule 21), and whether the package exists there was not checked.

## The kits

`sandboxes/<kit>/` holds `sandbox.json` (the agent, its pinned version, the base image, what it runs, the memory and CPUs, the credential
variables) and the `Containerfile` that builds the image. Everything is pinned (rule 9): an exact base tag and an exact agent version,
and `check.py` fails a Containerfile that does not install that same pair. There is one kit so far, `claude`.

## The commands

```bash
qh --sandbox credential --kit claude          # optional: a key or a token as a Podman secret; without it you sign in inside
qh --sandbox create demo --kit claude --apply
qh --sandbox start demo                       # the first start builds the image: minutes
qh --sandbox attach demo                      # the terminal of the container (a tmux: type `claude`)
qh --sandbox ls
qh --sandbox stop demo
qh --sandbox rm demo --apply                  # keeps its folders and the image; --purge --apply deletes them, with the name typed
```

**No API key is needed.** Without a kept credential the unit has none: `attach`, run `claude` and sign in with `/login` (a Claude subscription
works, as in an editor), or make a long-lived token with `claude setup-token` and keep it with `qh --sandbox credential --credential-env
CLAUDE_CODE_OAUTH_TOKEN`. What the sign-in gives is kept in the sandbox's own home folder (`sandbox-<name>/home`) and survives restarts.
`--no-credential` forces the sign-in inside even when a credential is kept.

`rm --purge` also removes the kit's image (about 1 GB; the next start builds it again) when no other sandbox of the kit still uses it.

`create` and `rm` show what they would do and act only with `--apply`. `--workspace PATH` hands a folder of yours over as the workspace
(`/work`): read-write, and relabelled for the container (`:z`). Without it the workspace is a folder of the sandbox's own,
`~/.config/containers/volumes/sandbox-<name>/work`. `--cpus`, `--ram` (MiB) and `--credential-env` change what the kit says.
A folder is refused when it is the system, the whole home, or anything that holds `~/.ssh`, the Podman secrets or this tool's own files.

## What it does not do

- **The credential is inside the VM**, a key from its environment or the sign-in in its home folder: a process in the sandbox can read it. The planned
  fix is a gateway container on a network with no way out, which holds the real key; this first step does not have it.
- **The network is open.** The sandbox reaches the internet like any container; a "deny by default" list comes with that gateway.
- **A folder you hand over is writable by the agent**, hooks and build files included. Hand over a copy, or a folder you can restore.
  Its SELinux label also changes to `container_file_t` (`:z`) and stays that way after the sandbox is gone; `restorecon -R <folder>` puts it
  back (the tool may need `policycoreutils`).
- **It is slower**: a microVM starts in about twice the time, and many small files on a shared folder cost several times more.
- **No health probe** (no `podman exec` in a microVM): `qh --sandbox ls` shows the systemd state only.
- **Leaving the console does not stop the sandbox**; the tmux inside keeps the session. Attached again the screen can look blank until it is
  redrawn: resize the window, or press `Ctrl-b r`.
