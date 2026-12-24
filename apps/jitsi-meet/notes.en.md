**First access**: open the tailnet address, type a room name and share the link. Camera and microphone only work over HTTPS (or on `http://localhost:8459` on this machine). With the login option, open rooms with `admin` and the password on this page; without the option that password is not used.

**Audio and video** go to this machine over UDP 10000, outside the tailnet proxy. The addresses announced are this machine's tailscale and LAN ones, so people need to be on your tailnet or network. Open 10000/udp in the firewall. A call between two people goes directly between them.
