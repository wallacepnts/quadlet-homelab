#!/bin/sh
set -e

conf=/etc/yggdrasil-network/yggdrasil.conf
mkdir -p /etc/yggdrasil-network

if [ ! -s "$conf" ]; then
  peers=$(printf '%s\n' ${YGG_PEERS:-} | jq -R . | jq -s .)
  yggdrasil -genconf -json \
    | jq --argjson peers "$peers" '.Peers = $peers | .AdminListen = "unix:///etc/yggdrasil-network/yggdrasil.sock"' \
    > "$conf.new"
  mv "$conf.new" "$conf"
  chmod 600 "$conf"
fi

exec yggdrasil -useconffile "$conf"
