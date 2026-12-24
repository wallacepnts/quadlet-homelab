**First access**: open `http://<this machine's address>:8291` and sign in with the password shown on this page. The first scan starts by itself and repeats every 5 minutes.

**It uses the host's network**, so anyone on your LAN can reach the page (and needs the password), and the usual tailnet proxy does not find it. To open it on the tailnet, uncomment the `lan-orangutan` entry in tsdproxy's `lists.yaml` and put this machine's tailscale address in it. To reach it from another device on the LAN, open 8291/tcp in the firewall.

**What rootless changes**: nmap scans without raw sockets, by connecting to common ports. A device that answers none of them and has not talked to this machine may be missing from the list.
