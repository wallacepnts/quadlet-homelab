Two proxies, both listening on this machine only (not on the network):

- **SOCKS5:** `127.0.0.1:9050` (use `socks5h://` so names are resolved through Tor too);
- **HTTP:** `127.0.0.1:8134`.

Another container on the `tsdproxy-net` network reaches them by name: `tor:9050` and `tor:8118`. Point a browser or a downloader at one of them to leave through Tor. The first start takes about a minute to build a circuit.

Tor hides where you come from, not what you send: a site you log in to still knows who you are.
