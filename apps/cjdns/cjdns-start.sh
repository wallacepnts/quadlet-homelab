#!/bin/sh
set -e

conf=/etc/cjdns/cjdroute.conf
mkdir -p /etc/cjdns

if [ ! -s "$conf" ]; then
  cjdroute --genconf | cjdroute --cleanconf \
    | jq '.interfaces.UDPInterface |= map(.bind |= sub(":[0-9]+$"; ":51821"))' > "$conf.new"
  mv "$conf.new" "$conf"
  chmod 600 "$conf"
fi

exec cjdroute --nobg < "$conf"
