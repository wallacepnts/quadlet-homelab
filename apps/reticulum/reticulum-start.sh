#!/bin/sh
set -e

dir=/home/rns/.reticulum
mkdir -p "$dir"

if [ ! -s "$dir/config" ]; then
  {
    cat <<'EOF'
[reticulum]
  enable_transport = no
  share_instance = yes
  shared_instance_port = 37428
  instance_control_port = 37429

[logging]
  loglevel = 4

[interfaces]
  [[Reticulum TCP server]]
    type = TCPServerInterface
    enabled = yes
    listen_ip = 0.0.0.0
    listen_port = 4242
EOF
    if [ -n "${RNS_CONNECT:-}" ]; then
      echo "  [[Public gateway]]"
      echo "    type = TCPClientInterface"
      echo "    enabled = yes"
      echo "    target_host = ${RNS_CONNECT%:*}"
      echo "    target_port = ${RNS_CONNECT##*:}"
    fi
  } > "$dir/config.new"
  mv "$dir/config.new" "$dir/config"
fi

exec rnsd
