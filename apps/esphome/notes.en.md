**Create a device**: open the dashboard, *New device*, and follow the wizard; the firmware is compiled here and installed from your browser by USB (plug the board into the computer you are browsing from) or over the air for devices already running ESPHome. Your configurations are the YAML files in the app's `config` folder, which you can also edit from the host.

**Online status uses ping**: the container cannot see the LAN's mDNS, so a device shows online only if it answers to its IP. Give each device a fixed address (or a DHCP reservation) and set `use_address` in its configuration, instead of relying on `name.local`. Home Assistant finds the devices on its own, through its own network.

**No sign-in by default**: whoever reaches the address can read your Wi-Fi password and the keys of your devices, so keep it to the tailnet, or set `USERNAME` and `PASSWORD` in the app's variables.

**The first build downloads the toolchain** (a few hundred MB for each chip family) into the `cache` folder; the next ones are much faster. The panel's backup stops the app and copies the configurations, the build files and the cache.
