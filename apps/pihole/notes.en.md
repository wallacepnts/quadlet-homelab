**Open it at `/admin/`**: the address alone answers 404. Sign in with the password the install shows (the panel's login button shows it again).

**The DNS is on port 5336 of the host**, not 53: a rootless container cannot open a port below 1024. Devices and routers can only use port 53, so pick one way in:
- let the user open it: `sudo sysctl -w net.ipv4.ip_unprivileged_port_start=53` (and make it permanent in `/etc/sysctl.d/`), then change the unit's `PublishPort` to `53:5353` in the app's own lines; or
- redirect 53 to 5336 in the host's firewall (nftables or firewalld).

Other apps on the tailnet network can already use it, as `pihole` on port `5353`.

**Do not expose it to the internet**: it answers any address that reaches the port (an open resolver can be used for attacks). Keep it to your LAN and your tailnet.

**First start takes about a minute**: it downloads the blocklist (about 80 thousand domains) and rebuilds it weekly by itself. Add lists, allow or deny domains and group devices in the web interface.
