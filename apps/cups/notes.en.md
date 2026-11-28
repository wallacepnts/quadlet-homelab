**Sign in.** The web interface asks for the administrator (user `admin`, password shown at the install) only for the admin pages: printers, jobs and the queue can be seen without it. Open it through the tailnet address: that one is https, so the password does not cross the network in the clear. On the local network (`http://<host>:6631`) the password goes in plain text.

**Adding a printer.** Administration → Add Printer, by address: `ipp://<printer>/ipp/print` (modern printers, no driver needed) or `socket://<printer>:9100` (JetDirect). Printers are not found on their own: discovery needs multicast, which the container does not have. USB printers are not passed through to the container.

**Printing from your devices.** Point them at `ipp://<host>:6631/printers/<name>` (or the https address of the tailnet for the devices that are on it). The port is 6631 and not 631 because a rootless Podman cannot publish ports below 1024.

**Drivers.** The image carries CUPS and cups-filters built from source, and no printer drivers: printers that speak IPP Everywhere / AirPrint work as they are. For one that needs a driver (HPLIP, `epson-inkjet-printer-escpr`…), put its `.deb` (or `.ppd`) in `~/.config/containers/volumes/cups/drivers/` and restart `cups`: the `.deb` files are installed at every start and the `.ppd` files join the list of drivers. The package must match the container's architecture. A queue with its driver on the server is shared as IPP, so Windows, Linux and Mac print to it without a driver of their own.

**Which image.** OpenPrinting publishes no image of CUPS. This is a community build (`jacobalberty/cups`) of the project's own source, with tags that follow CUPS's (`v2.4.20`).
