**First access**: open `http://<this machine's address>:8581` (the LAN address; there is no tailnet name, see below) and the setup wizard asks you to create the administrator. Then install the plugins for your devices and pair the bridge by scanning the QR code with the Home app (*Add Accessory*).

**It uses the host's network**, which HomeKit requires, so the usual tailnet proxy does not find it. To open the interface on the tailnet, uncomment the `homebridge` entry in tsdproxy's `lists.yaml` and put this machine's tailscale address in it.

**The firewall**: the iPhone must reach the bridge. Open 8581/tcp (the interface), 5353/udp (mDNS) and the bridge's own port; it is random on each start until you fix it with `bridge.port` in the configuration (*Config* in the interface), so fix it first.

**mDNS**: the image runs its own Avahi and this machine already has one, so the log warns of two mDNS stacks. If the Home app does not find the bridge, or loses it, see the project's guide for `ENABLE_AVAHI=0` with the host's Avahi sockets.

**Your data** (configuration, plugins, pairings) is in the app's `data` folder; losing the pairings means pairing again. The panel's backup stops the app and copies it.
