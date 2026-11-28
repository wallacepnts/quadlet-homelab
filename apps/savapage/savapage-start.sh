#!/bin/sh
# Start of the container: the folders that are bind-mounted from the host start empty and hide what the installer made, so they are
# filled from the copy kept in the image the first time; then the administrator's password is set from the secret, and supervisord takes over.
set -e
S=/opt/savapage/server
D=/usr/local/share/savapage-dist
for d in data custom ext logs; do
  [ -e "$S/$d/.qh-init" ] || { cp -a "$D/$d/." "$S/$d/"; touch "$S/$d/.qh-init"; }
  chown -R savapage:savapage "$S/$d"
done
[ -e /etc/cups/.qh-init ] || { cp -a "$D/cups/." /etc/cups/; touch /etc/cups/.qh-init; }
if [ -n "$SAVAPAGE_ADMIN_PASSWORD" ]; then
  f="$S/data/admin.properties"
  printf '%s\n' "admin.password=$SAVAPAGE_ADMIN_PASSWORD" > "$f"
  chown savapage:savapage "$f"
  chmod 600 "$f"
fi
exec /usr/bin/supervisord -c /etc/supervisor/supervisord.conf
