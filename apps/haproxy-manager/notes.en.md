**It uses the host's network**, as the project's container does, so the usual tailnet proxy does not find it: open `http://<this machine's address>:8209` and sign in as `admin` with the password the store shows. To reach it on the tailnet, add it to tsdproxy's `lists.yaml` with this machine's tailscale address.

**Ports below 1024**: the container runs rootless, so HAProxy cannot bind 80 and 443 unless the host allows it (`sysctl net.ipv4.ip_unprivileged_port_start=80`, which is a host setting). Keepalived and the shared virtual IP need real network privileges and do not work rootless.
