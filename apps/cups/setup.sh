#!/bin/bash
# Run at every start, after the image has made /config/etc: opens the web interface to the network and gives it an administrator.
set -e
# The folders the image keeps under /config: a bind mount starts empty and hides them, so they are made here, with the owners and modes the image gives them
mkdir -p /config/log /config/state/cache/cups/rss /config/state/run/cups/certs /config/state/spool/cups/tmp
chgrp lp /config/log /config/state/cache/cups /config/state/cache/cups/rss /config/state/spool/cups /config/state/spool/cups/tmp
chmod 770 /config/state/cache/cups; chmod 775 /config/state/cache/cups/rss; chmod 710 /config/state/spool/cups; chmod 1770 /config/state/spool/cups/tmp
chown root:lpadmin /config/state/run/cups/certs; chmod 711 /config/state/run/cups/certs
conf=/config/etc/cupsd.conf
# Listen on every address (the image listens on localhost only) and accept requests addressed to any name
sed -i 's/^Listen localhost:631$/Listen 0.0.0.0:631/' "$conf"
grep -q '^ServerAlias' "$conf" || sed -i '0,/^Listen /s//ServerAlias *\nListen /' "$conf"
# TLS is the reverse proxy's job here (the tailnet address is https): left to CUPS, the admin pages answer 426 "Upgrade Required" to a plain request
grep -q '^DefaultEncryption' "$conf" || sed -i '0,/^Listen /s//DefaultEncryption Never\nListen /' "$conf"
# Let the network reach the pages and the printers: `Order allow,deny` alone allows nobody
grep -q '^ *Allow all' "$conf" || sed -i 's/^\( *\)Order allow,deny$/\1Order allow,deny\n\1Allow all/' "$conf"
# The administrator: a system user of the group that CUPS trusts (SystemGroup lpadmin), with the password from the secret
user=${CUPS_ADMIN_USER:-admin}
if ! getent passwd "$user" >/dev/null; then useradd -M -s /usr/sbin/nologin -G lpadmin "$user"; fi
echo "$user:$CUPS_ADMIN_PASSWORD" | chpasswd
# The image ships the pt_BR jobs page with its accents encoded twice ("Usu&Atilde;&Acirc;¡rio" for "Usuário"): mended at every start
sed -i 's/&Atilde;&Acirc;¡/\&aacute;/g' /usr/share/cups/templates/pt_BR/jobs.tmpl
# Drivers of your own, from the folder `drivers` of the app: .deb packages are installed, .ppd files go to the list of drivers. A failure here does not stop the server
if [ -d /qh-drivers ]; then
  for deb in /qh-drivers/*.deb; do [ -e "$deb" ] && { dpkg -i "$deb" || echo "driver $deb was not installed"; }; done
  for ppd in /qh-drivers/*.ppd; do [ -e "$ppd" ] && { mkdir -p /usr/share/cups/model/custom && cp "$ppd" /usr/share/cups/model/custom/; }; done
fi
true
