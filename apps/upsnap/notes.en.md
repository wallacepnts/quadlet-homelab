**First access**: open `http://<this machine's address>:8457` and sign in with the account shown on this page. Add each device with its IP, MAC and netmask. Wake-on-LAN must be enabled on that machine, usually in the BIOS and in the network card.

**It uses the host's network**, so the usual tailnet proxy does not find it. To open it on the tailnet, uncomment the `upsnap` entry in tsdproxy's `lists.yaml` and put this machine's tailscale address in it. To reach it from another device on the LAN, open 8457/tcp in the firewall.

**What rootless changes**: the network scan and IP tracking do not work, so add devices by hand. Waking, ping and port checks work.
