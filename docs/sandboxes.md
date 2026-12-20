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
and `check.py` fails a Containerfile that does not install that same pair.

| Kit | What runs | Credential (inject mode) |
| --- | --- | --- |
| `claude` | Claude Code | `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN` |
| `codex` | OpenAI Codex | `OPENAI_API_KEY` |
| `gemini` | Gemini CLI | `GEMINI_API_KEY` |
| `shell` | no agent, only a shell | none: the gateway only tunnels |

`codex` and `gemini` are **not tested with their real APIs**: the images, the variable each agent reads the API address from and the
login inside the microVM still need a real run.

## The commands

```bash
qh --sandbox credential --kit claude          # optional: a key or a token as a Podman secret (kept out of the sandbox); without it you sign in inside
qh --sandbox create demo --kit claude --apply
qh --sandbox start demo                       # the first start builds the image: minutes
qh --sandbox attach demo                      # the terminal of the container (a tmux: type `claude`)
qh --sandbox ls                               # the mode of each: inject (the gateway holds the credential) or login
qh --sandbox allow demo --allow example.org   # one more host a tunnel may reach, at once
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
`~/.config/containers/volumes/sandbox-<name>/work`. `--cpus`, `--ram` (MiB), `--credential-env` and `--allow HOST` change what the kit says.
A folder is refused when it is the system, the whole home, or anything that holds `~/.ssh`, the Podman secrets or this tool's own files.

## The way out: a network with no route, and a gateway

A sandbox lives on a Podman network of its own (`Internal=true`): it has **no route out**, not to the internet (IPv4 or IPv6), not to the host. The only
other thing on that network is its **gateway**, an ordinary container (so it has the health probe) that is also on the host's network, and that does three things:

1. **The model API with the credential put in.** The sandbox is pointed at the gateway (`ANTHROPIC_BASE_URL`) and holds a token of its own, shaped like an
   API key and worth nothing anywhere else. The gateway checks it, puts the real credential into the request and sends it to `api.anthropic.com` over TLS; the
   real credential is a secret of the **gateway** only, never in the sandbox. This is the *inject* mode: you kept a credential first
   (`qh --sandbox credential`). With a subscription token (`CLAUDE_CODE_OAUTH_TOKEN`) it is sent as a bearer: it uses the same header the agent would send,
   but whether Anthropic's terms for subscription tokens allow a proxy in front is yours to check; an API key does not have the question.
2. **Tunnels to the hosts of a list, and no others.** `HTTPS_PROXY` points at the gateway; a `CONNECT host:443` to a host on the list goes through (npm, git
   over HTTPS, pip...) and anything else is refused. The gateway sees a name and a port, not the traffic: no TLS interception, no certificate to trust. The default list
   is in the kit (`egress.default`: npm, GitHub, PyPI); `--allow HOST` at create, or `qh --sandbox allow NAME --allow HOST` later, adds one at once
   (the gateway reads the file `~/.config/containers/volumes/sandbox-<name>/gateway/egress.txt` at each request). `*.example.org` is a separate entry from `example.org`.
3. **`/healthz`**, for its health probe.

In *login* mode (no credential kept, you sign in inside) the gateway does not hold anything: it only tunnels, and the list also carries the Anthropic hosts the
sign-in has to reach. The sign-in then lives in the sandbox, where a process of it can read it.

The gateway resolves the names it connects to by itself, asking the resolvers of the kit (`gateway.dns`): inside a container on that network the
network's own DNS comes first and answers `no such host` for anything outside, and a libc takes that answer.

## The panel

The **Sandboxes** page does all of the above without a terminal: keep the credential, create a sandbox from a kit (own folder or one of yours, inject or login mode, extra hosts, CPUs and memory), start, stop, the hosts its gateway lets through, logs (the sandbox's and the gateway's) and delete (the folders go only with "delete too" and the name typed). Each action is a job of `qh --sandbox …`, shown like an install. **Console** opens the agent's tmux session in the browser (`podman attach`; leave it open and the agent keeps running, close it and it stays up). Without the `krun` handler the page says so and what to install.

## A copy of a folder (`--clone`)

```bash
qh --sandbox create fix --clone ~/projects/site --apply
qh --sandbox pull fix            # shows what changed
qh --sandbox pull fix --apply    # brings it
```

The sandbox works on a copy (a `git clone` for a repository: commits, not uncommitted work, no hooks); the original is never mounted.
`pull` of a repository fetches the listed commits into `refs/sandbox/<name>/<branch>`: no branch or file of yours changes, you merge
what you want. It never runs git inside the sandbox's folder (the sandbox wrote its config). `pull` of a plain folder copies new and
changed files over the original and only lists deletions. A `.env` in the folder goes into the copy.

## A private Docker Engine (`--engine`)

```bash
qh --sandbox create build --engine --apply
```

Podman inside the microVM, with `docker` as its alias: the agent builds images and runs containers without touching the host's
Podman. Its storage is an ext4 file of its own (up to 20 GiB, sparse) mounted inside the VM, so images stay between restarts and go
with `rm --purge`. Inner containers share the VM's network: the way out is still the gateway, so a registry must be on the hosts list
(Docker Hub, GHCR and Quay are added). A program that does not use the proxy variables (BusyBox `wget` with HTTPS) does not get out.
The engine's unit keeps the capabilities that `newuidmap` and the disk mount need (`SYS_ADMIN`): the boundary is the microVM, the
agent's process runs as its user. Measured with the `claude` kit (pull, run, build, restart); the Podman there is Debian bookworm's (4.3).

## MCP servers (remote)

```bash
qh --sandbox mcp NAME --mcp github=https://api.githubcopilot.com/mcp/ --mcp-tools list_issues,get_issue --apply   # the token is asked, or read from stdin
qh --sandbox mcp NAME                      # list
qh --sandbox mcp NAME --mcp-rm github --apply
```

The sandbox speaks to its gateway (`http://sandbox-NAME-gw:8080/mcp/<name>`, with a key of its own); the gateway speaks to the server
over HTTPS and puts the server's token in as a bearer. The token is a Podman secret of the gateway: it is not in the sandbox's unit,
folder or environment. With `--mcp-tools`, a `tools/call` of any other name is refused at the gateway (the tools are still listed);
calls are written to the gateway's log, by name. In a `claude` sandbox the servers are written into its `~/.claude.json`; for the other
kits add the address yourself (the key is `$SANDBOX_MCP_TOKEN`). Stop and start the sandbox after a change. Only servers over HTTP
with a fixed bearer token: no OAuth sign-in. What the agent sends to a server's tools leaves your machine.

### Local servers (stdio)

A server that speaks stdio (most of the `mcp/*` images, `uvx` and `npx` servers) runs in a container of its own, behind a small HTTP bridge
(`sandboxes/mcp_bridge.py`, standard library, mounted read-only), and the gateway reaches it by name:

```bash
qh --sandbox mcp NAME --mcp-stdio fetch=docker.io/mcp/fetch@sha256:<digest> --mcp-cmd 'mcp-server-fetch' --mcp-tools fetch --apply
qh --sandbox mcp NAME --mcp-stdio gh=docker.io/org/gh-mcp:2.1 --mcp-cmd 'gh-mcp' --mcp-env GITHUB_TOKEN --apply   # the value is asked, or read from stdin
```

The `mcp/*` images publish only `latest`, so they are pinned by digest: `podman pull docker.io/mcp/fetch && podman image inspect docker.io/mcp/fetch --format '{{index .RepoDigests 0}}'`.

The image is pinned (a version or a digest, never `latest`) and needs Python 3 (the bridge runs with the image's own `python`). The unit is
hardened (`DropCapability=ALL`, `ReadOnly=true`, `NoNewPrivileges`, `PidsLimit`) and sits on a network, `sandbox-NAME-mcpnet`, that only the
gateway shares: the sandbox cannot resolve or reach the server except through the gateway's `/mcp/<name>`, with its key and the tool list.
The token (`--mcp-env`) is a Podman secret of the server's container, not of the gateway. The server does have a route out, because
that is what a server such as `fetch` is for: what the agent asks it to do can leave your machine. Measured with `mcp/fetch` in a real `shell` sandbox (microVM, started, stopped and removed): initialize, a real fetch through the gateway called
from inside the microVM, a tool off the list refused, a wrong key refused, and the sandbox not resolving the server.
A server written in Node needs a Python in its image too (not tested); the Node bridge is not there.

## What it does not do

- **In login mode the credential is inside the VM**: a process in the sandbox can read the sign-in. Inject mode is the one that keeps it out.
- **It does not read what goes through a tunnel.** An allowed host is allowed for whatever the agent sends it: GitHub is on the default list, and a
  prompt-injected agent can push code there if a token or a key is in reach. Keep the list short, and give the sandbox no token it should not use.
- **A folder you hand over is writable by the agent**, hooks and build files included. Hand over a copy, or a folder you can restore.
  Its SELinux label also changes to `container_file_t` (`:z`) and stays that way after the sandbox is gone; `restorecon -R <folder>` puts it
  back (the tool may need `policycoreutils`).
- **It is slower**: a microVM starts in about twice the time, and many small files on a shared folder cost several times more.
- **No health probe on the sandbox itself** (no `podman exec` in a microVM): `qh --sandbox ls` shows the systemd state only; the gateway has its own.
- **Leaving the console does not stop the sandbox**; the tmux inside keeps the session. Attached again the screen can look blank until it is
  redrawn: resize the window, or press `Ctrl-b r`.
